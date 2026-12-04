# -*- coding: utf-8 -*-
"""Application « Parc Windows » : suivre et gérer un serveur Windows (hôte
Hyper-V, Active Directory) et les postes de son domaine, par SSH.

- Le serveur est un de ceux de l'application « SSH » (ou tout autre nom
  d'hôte de ~/.ssh/config) : la connexion se fait par clé, sans mot de passe.
- Chaque demande envoie un petit script PowerShell (« -EncodedCommand »). Les
  valeurs venues de la page ne sont jamais écrites dans ce script : elles
  partent à part, sur l'entrée de ssh, en JSON (base64). Le serveur répond en
  JSON (base64 aussi, entre deux repères), sans souci d'accents ni de page de
  code.
- Ce qui se passe dans une machine virtuelle (annuaire, stratégies de groupe,
  services d'une VM) passe par PowerShell Direct (Invoke-Command -VMName) avec
  un compte d'administration. Son mot de passe est dans le coffre de Windows
  (ou le trousseau du bureau sous Linux), jamais dans un fichier ; il part
  lui aussi par l'entrée de ssh, jamais sur la ligne de commande.
- Un nouveau mot de passe d'utilisateur n'est ni enregistré ni journalisé.
- Le tableau de bord est gardé dans donnees/parc.json ; la bulle relit ce
  fichier (alertes_dues) et le fait actualiser en arrière-plan à l'intervalle
  choisi.
"""
import base64
import datetime
import json
import re
import subprocess
import threading

import config
import ssh_cles
import systeme

NOM = "parc"
CIBLE_COFFRE = "MesOutils:parc:{serveur}:{compte}"
DELAI = 90             # secondes pour une demande ordinaire
DELAI_LONG = 300       # écriture d'une stratégie de groupe
MAX_SCRIPT = 30000     # longueur de la ligne de commande (limite de Windows : 32 767)
MAX_SITES = 500
MAX_EVENEMENTS = 50
FORMAT = "%Y-%m-%d %H:%M"
_verrou = threading.RLock()
_actualisation = threading.Lock()

RE_ALIAS = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]{0,63}$")
RE_TACHE = re.compile(r"^[^\x00-\x1f\"*?<>|]{1,200}$")
RE_SERVICE = re.compile(r"^[A-Za-z0-9_.\-$ ]{1,80}$")
RE_VM = re.compile(r"^[^\x00-\x1f\"'`$]{1,100}$")
RE_COMPTE = re.compile(r"^[A-Za-z0-9._\-]{1,64}(\\[A-Za-z0-9._\-$]{1,64}|@[A-Za-z0-9.\-]{1,200})?$")
RE_SAM = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]{0,19}\$?$")
RE_NOM_PERSONNE = re.compile(r"^[^\x00-\x1f\"\\/\[\]:;|=,+*?<>@]{1,64}$")
RE_DN = re.compile(r"^(OU|CN)=[^\x00-\x1f]{1,500}$", re.I)
RE_DOMAINE = re.compile(r"^(?=.{4,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
RE_REPONSE = re.compile(r"<<PARC:([A-Za-z0-9+/=]+):PARC>>")

# Résultats des tâches planifiées (LastTaskResult) qui ne sont pas des échecs.
TACHE_OK = 0
TACHE_EN_COURS = 0x41301
TACHE_JAMAIS = 0x41303
TACHE_PAS_ECHEC = {TACHE_OK, TACHE_EN_COURS, TACHE_JAMAIS, 0x41302, 0x41305, 0x41325}

DEFAUTS = {"serveur": "", "taches": [], "services": [], "vm_compte": "", "vm_annuaire": "",
           "gpo": "", "source_evenements": "", "seuil_disque": 10, "intervalle": 60}

# Clés de registre des listes de sites bloqués (stratégie « Utilisateur »).
CLES_NAVIGATEURS = [r"HKCU\Software\Policies\Google\Chrome\URLBlocklist",
                    r"HKCU\Software\Policies\Microsoft\Edge\URLBlocklist",
                    r"HKCU\Software\Policies\BraveSoftware\Brave\URLBlocklist"]
CLE_FIREFOX = r"HKCU\Software\Policies\Mozilla\Firefox\WebsiteFilter\Block"

_ANGLAIS = {
    "Tâche en échec : {nom}": "Task failed: {nom}",
    "Dernier passage le {date}, code {code}.": "Last run on {date}, code {code}.",
    "Disque {lettre} presque plein": "Drive {lettre} almost full",
    "{libre} libres sur {taille} ({pourcent} %).": "{libre} free out of {taille} ({pourcent}%).",
    "Contrôle du RAID : problème signalé": "RAID check: problem reported",
    "Contrôle du RAID absent depuis le {date}": "No RAID check since {date}",
    "Le dernier contrôle remonte à plus de deux jours.": "The last check is more than two days old.",
    "Machine virtuelle arrêtée : {nom}": "Virtual machine stopped: {nom}",
    "État : {etat}.": "State: {etat}.",
    "Serveur injoignable : {serveur}": "Server unreachable: {serveur}",
    "Trois essais de suite ont échoué. Dernière erreur : {erreur}": "Three attempts in a row failed. Last error: {erreur}",
    "Désactivé le {date}": "Disabled on {date}",
}


class ErreurParc(Exception):
    pass


def _texte(fr, **valeurs):
    texte = _ANGLAIS.get(fr, fr) if config.langue() == "en" else fr
    return texte.format(**valeurs) if valeurs else texte


def maintenant():
    """L'heure locale (remplacée par une horloge simulée dans les tests)."""
    return datetime.datetime.now().replace(second=0, microsecond=0)


# ---------------------------------------------------------------------------
# Réglages (outils.json, section « parc ») et données (donnees/parc.json)
# ---------------------------------------------------------------------------
def reglages():
    r = dict(DEFAUTS)
    r.update({k: v for k, v in config.section(NOM).items() if k in DEFAUTS})
    return r


def _lire():
    d = config.lire_donnees(NOM, None)
    d = d if isinstance(d, dict) else {}
    d.setdefault("etat", None)
    d.setdefault("echecs", 0)
    d.setdefault("derniere_erreur", "")
    d.setdefault("derniere_tentative", "")
    d.setdefault("vms_en_marche", [])
    d.setdefault("evenements", [])
    d.setdefault("vues", [])
    return d


def _ecrire(d):
    config.ecrire_donnees(NOM, d)


def _cible_coffre(r=None):
    r = r or reglages()
    return CIBLE_COFFRE.format(serveur=r["serveur"], compte=r["vm_compte"])


def _secret_vm(r):
    if not r["vm_compte"]:
        raise ErreurParc("Indiquez le compte d'administration des machines virtuelles dans les réglages.")
    secret = systeme.secret_lire(_cible_coffre(r))
    if not secret:
        raise ErreurParc("Mot de passe du compte d'administration absent : saisissez-le dans les réglages.")
    return secret


def _liste_taches(valeur):
    taches = []
    for t in valeur if isinstance(valeur, list) else []:
        t = t if isinstance(t, dict) else {"nom": t}
        nom = str(t.get("nom") or "").strip()
        journal = str(t.get("journal") or "").strip()
        if not nom:
            continue
        if not RE_TACHE.match(nom):
            raise ErreurParc(f"Nom de tâche invalide : {nom}")
        if journal and not re.match(r"^([A-Za-z]:\\|\\\\)[^\x00-\x1f\"*?<>|]{0,250}$", journal):
            raise ErreurParc(f"Chemin de journal invalide : {journal}")
        if not any(x["nom"].lower() == nom.lower() for x in taches):
            taches.append({"nom": nom, "journal": journal})
    return taches


def _liste_services(valeur):
    services = []
    for s in valeur if isinstance(valeur, list) else []:
        s = s if isinstance(s, dict) else {"nom": s}
        nom = str(s.get("nom") or "").strip()
        vm = str(s.get("vm") or "").strip()
        if not nom:
            continue
        if not RE_SERVICE.match(nom):
            raise ErreurParc(f"Nom de service invalide : {nom}")
        if vm and not RE_VM.match(vm):
            raise ErreurParc(f"Nom de machine virtuelle invalide : {vm}")
        if not any(x["nom"].lower() == nom.lower() and x["vm"].lower() == vm.lower() for x in services):
            services.append({"nom": nom, "vm": vm})
    return services


def lire_reglages(_d=None):
    r = reglages()
    try:
        enregistre = bool(r["serveur"] and r["vm_compte"] and systeme.secret_lire(_cible_coffre(r)))
    except Exception:  # noqa: BLE001  (coffre indisponible)
        enregistre = False
    serveurs = [{"alias": s["alias"], "nom": s["nom"]} for s in ssh_cles.lister()]
    etat = _lire()["etat"] or {}
    return {"reglages": r, "mot_de_passe_enregistre": enregistre, "serveurs_ssh": serveurs,
            "vms": [v["nom"] for v in etat.get("vms") or []]}


def enregistrer_reglages(d):
    """Enregistre les réglages ; le mot de passe, s'il est donné, va au coffre."""
    serveur = str(d.get("serveur") or "").strip()
    if serveur and not RE_ALIAS.match(serveur):
        raise ErreurParc("Nom de serveur SSH invalide (lettres, chiffres, . _ -).")
    compte = str(d.get("vm_compte") or "").strip()
    if compte and not RE_COMPTE.match(compte):
        raise ErreurParc("Compte invalide (ex. DOMAINE\\administrateur).")
    vm_annuaire = str(d.get("vm_annuaire") or "").strip()
    if vm_annuaire and not RE_VM.match(vm_annuaire):
        raise ErreurParc(f"Nom de machine virtuelle invalide : {vm_annuaire}")
    gpo = str(d.get("gpo") or "").strip()
    if gpo and not re.match(r"^[^\x00-\x1f\"]{1,200}$", gpo):
        raise ErreurParc("Nom de stratégie de groupe invalide.")
    source = str(d.get("source_evenements") or "").strip()
    if source and not re.match(r"^[A-Za-z0-9 ._\-]{1,100}$", source):
        raise ErreurParc("Source d'événements invalide (lettres, chiffres, espaces, . _ -).")
    try:
        seuil = int(d.get("seuil_disque", 10))
        intervalle = int(d.get("intervalle", 60))
    except (TypeError, ValueError):
        raise ErreurParc("Le seuil et l'intervalle doivent être des nombres.") from None
    if not 1 <= seuil <= 50:
        raise ErreurParc("Le seuil d'alerte des disques doit être entre 1 et 50 %.")
    if intervalle != 0 and not 15 <= intervalle <= 1440:
        raise ErreurParc("L'intervalle doit être entre 15 et 1 440 minutes (0 : jamais).")
    valeurs = {"serveur": serveur, "taches": _liste_taches(d.get("taches")),
               "services": _liste_services(d.get("services")), "vm_compte": compte, "vm_annuaire": vm_annuaire,
               "gpo": gpo, "source_evenements": source, "seuil_disque": seuil, "intervalle": intervalle}
    ancien = reglages()
    mot_de_passe = d.get("mot_de_passe") or ""
    if mot_de_passe:
        if not (serveur and compte):
            raise ErreurParc("Choisissez le serveur et le compte avant le mot de passe.")
        if not systeme.secret_ecrire(_cible_coffre(valeurs), compte, mot_de_passe):
            raise ErreurParc("Le mot de passe n'a pas pu être rangé dans le coffre.")
    elif (ancien["serveur"], ancien["vm_compte"]) != (serveur, compte) and ancien["serveur"] and ancien["vm_compte"]:
        # Le compte a changé : l'ancien mot de passe n'a plus de raison d'être.
        systeme.secret_supprimer(_cible_coffre(ancien))
    config.modifier_section(NOM, **valeurs)
    if ancien["serveur"] != serveur:
        with _verrou:
            _ecrire({})
    return lire_reglages()


def oublier_mot_de_passe(_d=None):
    r = reglages()
    if r["serveur"] and r["vm_compte"]:
        systeme.secret_supprimer(_cible_coffre(r))
    return lire_reglages()


# ---------------------------------------------------------------------------
# Exécution d'un script PowerShell sur le serveur (ou dans une de ses VM)
# ---------------------------------------------------------------------------
ENVELOPPE = r"""$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
function Sortir([string]$t) { [Console]::Out.WriteLine('<<PARC:' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($t)) + ':PARC>>') }
try {
  $PARC_l = [Console]::In.ReadLine()
  $PARC_P = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($PARC_l.Substring($PARC_l.LastIndexOf(':') + 1))) | ConvertFrom-Json
  __APPEL__
  Sortir ('{"ok":true,"r":' + [string](@($PARC_S)[-1]) + '}')
} catch { Sortir (ConvertTo-Json -InputObject @{ ok = $false; erreur = [string]$_.Exception.Message } -Compress) }
"""
# Sur le serveur : le corps dans un bloc enfant. Dans une VM : PowerShell
# Direct, avec le compte d'administration (mot de passe lu sur l'entrée).
APPEL_LOCAL = "$Entree = $PARC_P.a\n  $PARC_S = & {\n__CORPS__\n  }"
APPEL_VM = ("$PARC_C = New-Object System.Management.Automation.PSCredential($PARC_P.u, (ConvertTo-SecureString $PARC_P.s -AsPlainText -Force))\n"
            "  $PARC_S = Invoke-Command -VMName $PARC_P.v -Credential $PARC_C -ErrorAction Stop -ArgumentList $PARC_P.a -ScriptBlock {\n"
            "param($Entree)\n__CORPS__\n  }")
DEBUT_CORPS = ("$ErrorActionPreference = 'Stop'\n$ProgressPreference = 'SilentlyContinue'\n"
               "$A = $Entree | ConvertFrom-Json\n"
               "function D($x) { if ($x -and $x.Year -gt 2000) { $x.ToString('yyyy-MM-dd HH:mm') } else { '' } }\n")
FIN_CORPS = "\nConvertTo-Json -InputObject $R -Depth 6 -Compress"


def script_complet(corps, vm=False):
    """Le script envoyé : l'enveloppe (lecture des valeurs, réponse) autour
    du corps, exécuté sur le serveur ou dans une VM."""
    appel = (APPEL_VM if vm else APPEL_LOCAL).replace("__CORPS__", DEBUT_CORPS + corps + FIN_CORPS)
    return ENVELOPPE.replace("__APPEL__", appel)


def _commande(alias, script):
    encode = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    distant = "powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand " + encode
    if len(distant) > MAX_SCRIPT:
        raise ErreurParc("Demande trop longue pour le serveur.")
    return [ssh_cles.SSH, "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
            "-o", "StrictHostKeyChecking=accept-new", alias, distant]


def _message_distant(message):
    """Messages d'Active Directory et de PowerShell les plus courants, en
    français (les autres sont rendus tels quels)."""
    m = (message or "").strip()
    bas = m.lower()
    if "password does not meet" in bas or "ne répond pas aux exigences" in bas:
        return "Le mot de passe ne respecte pas les règles du domaine (longueur, complexité ou historique)."
    if "already in use" in bas or "already exists" in bas or "existe déjà" in bas:
        return "Ce nom existe déjà dans l'annuaire."
    if "cannot find an object with identity" in bas or "impossible de trouver un objet" in bas:
        return "Compte introuvable dans l'annuaire."
    if "the credential is invalid" in bas or "nom d'utilisateur ou mot de passe incorrect" in bas \
            or "user name or password is incorrect" in bas or "informations d'identification" in bas:
        return "Le compte d'administration ou son mot de passe est refusé par la machine virtuelle."
    if "unable to find a virtual machine" in bas or "unable to find the virtual machine" in bas \
            or "impossible de trouver un ordinateur virtuel" in bas:
        return "Machine virtuelle introuvable sur le serveur."
    if "the virtual machine" in bas and "is not in running state" in bas:
        return "La machine virtuelle n'est pas démarrée."
    if "not loaded because no valid module file" in bas or "aucun fichier de module valide" in bas:
        return "Le module PowerShell nécessaire n'est pas installé à cet endroit (Active Directory ou GroupPolicy)."
    return m or "Erreur inconnue du serveur."


def executer(corps, args=None, vm="", delai=DELAI, r=None):
    """Lance le corps PowerShell sur le serveur (ou dans la VM « vm ») et
    rend sa valeur $R. Les valeurs de « args » sont lues par le script dans
    $A, sans jamais être écrites dans son texte."""
    r = r or reglages()
    alias = r["serveur"]
    if not alias:
        raise ErreurParc("Choisissez d'abord le serveur dans les réglages.")
    if not RE_ALIAS.match(alias):
        raise ErreurParc("Nom de serveur SSH invalide (lettres, chiffres, . _ -).")
    charge = {"a": json.dumps(args or {}, ensure_ascii=False), "v": "", "u": "", "s": ""}
    if vm:
        charge.update(v=vm, u=r["vm_compte"], s=_secret_vm(r))
    entree = "X:" + base64.b64encode(json.dumps(charge, ensure_ascii=False).encode("utf-8")).decode("ascii") + "\n"
    commande = _commande(alias, script_complet(corps, vm=bool(vm)))
    try:
        p = subprocess.run(commande, input=entree, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=delai, **systeme.options_sans_fenetre())
    except subprocess.TimeoutExpired:
        raise ErreurParc("Le serveur ne répond pas (délai dépassé).") from None
    except FileNotFoundError:
        raise ErreurParc("Le programme ssh est introuvable sur ce PC.") from None
    trouve = RE_REPONSE.findall(p.stdout or "")
    if not trouve:
        if p.returncode == 255 or (p.stderr or "").strip():
            raise ErreurParc(ssh_cles._message_erreur(p.stderr))
        raise ErreurParc("Réponse inattendue du serveur.")
    try:
        reponse = json.loads(base64.b64decode(trouve[-1]).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ErreurParc("Réponse illisible du serveur.") from None
    if not reponse.get("ok"):
        raise ErreurParc(_message_distant(reponse.get("erreur")))
    return reponse.get("r")


def _vm_annuaire(r):
    """La VM qui porte l'annuaire (contrôleur de domaine), ou "" : le serveur
    lui-même."""
    return r["vm_annuaire"]


# ---------------------------------------------------------------------------
# Tableau de bord
# ---------------------------------------------------------------------------
CORPS_ETAT = r"""
$os = Get-CimInstance Win32_OperatingSystem
$R = @{ nom = $env:COMPUTERNAME; systeme = [string]$os.Caption; demarre = (D $os.LastBootUpTime); disques = @(); vms = @(); taches = @(); evenement = $null; hyperv = $false }
$R.disques = @(Get-Volume | Where-Object { $_.DriveLetter -and $_.Size -gt 0 } | Sort-Object DriveLetter | ForEach-Object {
  @{ lettre = [string]$_.DriveLetter; nom = [string]$_.FileSystemLabel; taille = [int64]$_.Size; libre = [int64]$_.SizeRemaining; sante = [string]$_.HealthStatus } })
if (Get-Command Get-VM -ErrorAction SilentlyContinue) {
  $R.hyperv = $true
  $R.vms = @(Get-VM | Sort-Object Name | ForEach-Object {
    @{ nom = [string]$_.Name; etat = [string]$_.State; memoire = [int64]$_.MemoryAssigned; duree = [int64]$_.Uptime.TotalSeconds; processeur = [int]$_.CPUUsage } })
}
foreach ($n in @($A.taches)) {
  $chemin = '\'; $nom = [string]$n
  if ($nom -match '^(\\.*\\)([^\\]+)$') { $chemin = $matches[1]; $nom = $matches[2] }
  $t = Get-ScheduledTask -TaskPath $chemin -TaskName $nom -ErrorAction SilentlyContinue
  if (-not $t) { $R.taches += @{ nom = [string]$n; trouvee = $false }; continue }
  $i = $t | Get-ScheduledTaskInfo
  $R.taches += @{ nom = [string]$n; trouvee = $true; etat = [string]$t.State; derniere = (D $i.LastRunTime); resultat = [int64]$i.LastTaskResult; prochaine = (D $i.NextRunTime) }
}
if ($A.source) {
  $e = $null
  try { $e = Get-WinEvent -FilterHashtable @{ LogName = 'Application'; ProviderName = [string]$A.source } -MaxEvents 1 -ErrorAction Stop } catch { }
  if ($e) {
    $m = [string]$e.Message
    if ($m.Length -gt 600) { $m = $m.Substring(0, 600) }
    $R.evenement = @{ date = (D $e.TimeCreated); niveau = [int]$e.Level; id = [int]$e.Id; message = $m.Trim() }
  } else { $R.evenement = @{ date = ''; niveau = 0; id = 0; message = '' } }
}
"""


def _horodatage(texte):
    try:
        return datetime.datetime.strptime(texte or "", FORMAT)
    except ValueError:
        return None


def actualiser(_d=None):
    """Relève l'état du serveur et le garde pour la bulle."""
    r = reglages()
    with _verrou:
        d = _lire()
        d["derniere_tentative"] = maintenant().strftime(FORMAT)
        _ecrire(d)
    try:
        etat = executer(CORPS_ETAT, {"taches": [t["nom"] for t in r["taches"]], "source": r["source_evenements"]}, r=r)
    except ErreurParc as erreur:
        with _verrou:
            d = _lire()
            d["echecs"] += 1
            d["derniere_erreur"] = str(erreur)
            if d["echecs"] == 3:
                _evenement(d, "injoignable:" + maintenant().strftime(FORMAT),
                           "Serveur injoignable : {serveur}", {"serveur": r["serveur"]},
                           "Trois essais de suite ont échoué. Dernière erreur : {erreur}", {"erreur": str(erreur)})
            _ecrire(d)
        raise
    etat = etat if isinstance(etat, dict) else {}
    etat["date"] = maintenant().strftime(FORMAT)
    with _verrou:
        d = _lire()
        en_marche = [v["nom"] for v in etat.get("vms") or [] if v.get("etat") == "Running"]
        for v in etat.get("vms") or []:
            if v["nom"] in d["vms_en_marche"] and v.get("etat") != "Running":
                _evenement(d, f"vm:{v['nom']}:{etat['date']}", "Machine virtuelle arrêtée : {nom}", {"nom": v["nom"]},
                           "État : {etat}.", {"etat": v.get("etat", "")})
        d.update(etat=etat, echecs=0, derniere_erreur="", vms_en_marche=en_marche)
        _ecrire(d)
    return etat_complet()


def _evenement(d, ident, titre, valeurs_titre, detail, valeurs_detail):
    if any(e["id"] == ident for e in d["evenements"]):
        return
    d["evenements"].append({"id": ident, "titre": titre, "vt": valeurs_titre, "detail": detail, "vd": valeurs_detail,
                            "quand": maintenant().strftime(FORMAT)})
    d["evenements"] = d["evenements"][-MAX_EVENEMENTS:]


def _date_lisible(texte):
    """« 2026-03-09 21:00 » → « 09/03/2026 21:00 » (comme la page, en français
    comme en anglais britannique)."""
    d = _horodatage(texte)
    return d.strftime("%d/%m/%Y %H:%M") if d else (texte or "?")


def _taille(octets):
    octets = float(octets or 0)
    for unite in ("o", "Ko", "Mo", "Go", "To"):
        if octets < 1024 or unite == "To":
            return f"{octets:.0f} {unite}" if unite in ("o", "Ko", "Mo") else f"{octets:.1f} {unite}".replace(".0 ", " ")
        octets /= 1024
    return ""


def problemes(etat, r=None):
    """Les problèmes visibles dans un relevé : [{id, titre, detail, genre}]
    (titre et detail en français, avec leurs valeurs)."""
    r = r or reglages()
    sortie = []
    if not etat:
        return sortie
    jour = (etat.get("date") or "")[:10]
    for t in etat.get("taches") or []:
        code = t.get("resultat")
        if t.get("trouvee") and t.get("derniere") and code is not None and code not in TACHE_PAS_ECHEC:
            sortie.append({"genre": "tache", "id": f"tache:{t['nom']}:{t['derniere']}",
                           "titre": ("Tâche en échec : {nom}", {"nom": t["nom"]}),
                           "detail": ("Dernier passage le {date}, code {code}.",
                                      {"date": _date_lisible(t["derniere"]), "code": f"0x{int(code) & 0xFFFFFFFF:X}"})})
    for disque in etat.get("disques") or []:
        taille, libre = disque.get("taille") or 0, disque.get("libre") or 0
        if taille and libre * 100 < taille * r["seuil_disque"]:
            sortie.append({"genre": "disque", "id": f"disque:{disque['lettre']}:{jour}",
                           "titre": ("Disque {lettre} presque plein", {"lettre": disque["lettre"] + ":"}),
                           "detail": ("{libre} libres sur {taille} ({pourcent} %).",
                                      {"libre": _taille(libre), "taille": _taille(taille),
                                       "pourcent": round(libre * 100 / taille)})})
    ev = etat.get("evenement")
    if ev and r["source_evenements"]:
        quand = _horodatage(ev.get("date"))
        if ev.get("niveau") in (1, 2, 3):
            sortie.append({"genre": "raid", "id": f"raid:{ev.get('date')}", "titre": ("Contrôle du RAID : problème signalé", {}),
                           "detail": (ev.get("message") or "", {})})
        releve = _horodatage(etat.get("date")) or maintenant()
        if not quand or releve - quand > datetime.timedelta(hours=48):
            sortie.append({"genre": "raid", "id": f"raid-ancien:{ev.get('date') or 'jamais'}:{jour}",
                           "titre": ("Contrôle du RAID absent depuis le {date}", {"date": _date_lisible(ev.get("date"))}),
                           "detail": ("Le dernier contrôle remonte à plus de deux jours.", {})})
    return sortie


def etat_complet(_d=None):
    """Ce que montre le tableau de bord, sans se connecter au serveur."""
    r = reglages()
    d = _lire()
    return {"configure": bool(r["serveur"]), "serveur": r["serveur"], "etat": d["etat"],
            "echecs": d["echecs"], "derniere_erreur": d["derniere_erreur"],
            "derniere_tentative": d["derniere_tentative"], "seuil_disque": r["seuil_disque"],
            "annuaire": bool(r["vm_compte"] or not r["vm_annuaire"]), "gpo": r["gpo"],
            "source_evenements": r["source_evenements"],
            "taches": r["taches"], "services": r["services"],
            "problemes": [{"genre": p["genre"], "titre": _texte(p["titre"][0], **p["titre"][1]),
                           "detail": _texte(p["detail"][0], **p["detail"][1])} for p in problemes(d["etat"], r)]}


# ---------------------------------------------------------------------------
# Pour la bulle
# ---------------------------------------------------------------------------
def _actualiser_en_fond():
    if not _actualisation.acquire(blocking=False):
        return
    try:
        actualiser()
    except Exception:  # noqa: BLE001  (l'échec est compté dans parc.json)
        pass
    finally:
        _actualisation.release()


def alertes_dues():
    """Les problèmes pas encore vus : [{id, titre, detail}]. Lance au besoin
    une actualisation en arrière-plan (jamais d'attente ici)."""
    r = reglages()
    if not r["serveur"]:
        return []
    d = _lire()
    if r["intervalle"]:
        derniere = _horodatage(d["derniere_tentative"])
        if not derniere or maintenant() - derniere >= datetime.timedelta(minutes=r["intervalle"]):
            threading.Thread(target=_actualiser_en_fond, daemon=True).start()
    vues = set(d["vues"])
    dues = [{"id": p["id"], "titre": _texte(p["titre"][0], **p["titre"][1]),
             "detail": _texte(p["detail"][0], **p["detail"][1])}
            for p in problemes(d["etat"], r) if p["id"] not in vues]
    dues += [{"id": e["id"], "titre": _texte(e["titre"], **e.get("vt", {})), "detail": _texte(e["detail"], **e.get("vd", {}))}
             for e in d["evenements"] if e["id"] not in vues]
    return dues


def marquer_alerte(identifiant):
    with _verrou:
        d = _lire()
        if identifiant in d["vues"]:
            return False
        d["vues"] = (d["vues"] + [identifiant])[-300:]
        _ecrire(d)
        return True


# ---------------------------------------------------------------------------
# Tâches, services, redémarrage
# ---------------------------------------------------------------------------
def _tache(nom):
    t = next((x for x in reglages()["taches"] if x["nom"].lower() == str(nom or "").lower()), None)
    if not t:
        raise ErreurParc("Cette tâche ne fait pas partie des tâches suivies.")
    return t


CORPS_TACHES_DISPONIBLES = r"""
$R = @{ taches = @(Get-ScheduledTask | Where-Object { $_.TaskPath -notlike '\Microsoft\*' } | Sort-Object TaskPath, TaskName | ForEach-Object {
  $n = if ($_.TaskPath -eq '\') { $_.TaskName } else { $_.TaskPath + $_.TaskName }
  @{ nom = [string]$n; etat = [string]$_.State; description = [string]$_.Description } }) }
"""

CORPS_LANCER_TACHE = r"""
$chemin = '\'; $nom = [string]$A.nom
if ($nom -match '^(\\.*\\)([^\\]+)$') { $chemin = $matches[1]; $nom = $matches[2] }
Start-ScheduledTask -TaskPath $chemin -TaskName $nom
$R = @{ ok = $true }
"""

CORPS_JOURNAL = r"""
$f = $null
if (Test-Path -LiteralPath $A.chemin -PathType Container) {
  $f = Get-ChildItem -LiteralPath $A.chemin -File | Where-Object { $_.Extension -in '.log', '.txt' } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
} elseif (Test-Path -LiteralPath $A.chemin -PathType Leaf) { $f = Get-Item -LiteralPath $A.chemin }
if (-not $f) { $R = @{ fichier = ''; lignes = @() } }
else { $R = @{ fichier = $f.FullName; modifie = (D $f.LastWriteTime); lignes = @(Get-Content -LiteralPath $f.FullName -Tail 60 | ForEach-Object { [string]$_ }) } }
"""

CORPS_SERVICES = r"""
$R = @{ services = @(foreach ($n in @($A.noms)) {
  $s = Get-Service -Name $n -ErrorAction SilentlyContinue
  if ($s) { @{ nom = [string]$n; affiche = [string]$s.DisplayName; etat = [string]$s.Status } } else { @{ nom = [string]$n; affiche = ''; etat = 'Absent' } } }) }
"""

CORPS_REDEMARRER_SERVICE = r"""
Restart-Service -Name $A.nom -Force
$R = @{ etat = [string](Get-Service -Name $A.nom).Status }
"""

CORPS_REDEMARRER_SERVEUR = r"""
if ($env:COMPUTERNAME -ne [string]$A.nom) { throw 'NOM_DIFFERENT' }
& shutdown.exe /r /t ([int]$A.delai) /d p:0:0 /c ([string]$A.message) | Out-Null
if ($LASTEXITCODE -ne 0) { throw ('shutdown : code ' + $LASTEXITCODE) }
$R = @{ ok = $true }
"""

CORPS_ANNULER_REDEMARRAGE = r"""
& shutdown.exe /a | Out-Null
$R = @{ annule = ($LASTEXITCODE -eq 0) }
"""


def taches_disponibles(_d=None):
    return executer(CORPS_TACHES_DISPONIBLES)


def lancer_tache(d):
    t = _tache(d.get("nom"))
    executer(CORPS_LANCER_TACHE, {"nom": t["nom"]})
    return {"ok": True}


def journal_tache(d):
    t = _tache(d.get("nom"))
    if not t["journal"]:
        raise ErreurParc("Aucun journal n'est indiqué pour cette tâche (réglages).")
    return executer(CORPS_JOURNAL, {"chemin": t["journal"]})


def services(_d=None):
    """L'état des services choisis, sur le serveur et dans les VM."""
    r = reglages()
    par_cible = {}
    for s in r["services"]:
        par_cible.setdefault(s["vm"], []).append(s["nom"])
    sortie = []
    for vm, noms in par_cible.items():
        try:
            res = executer(CORPS_SERVICES, {"noms": noms}, vm=vm, r=r)
            for s in res.get("services") or []:
                sortie.append({**s, "vm": vm})
        except ErreurParc as erreur:
            sortie += [{"nom": n, "vm": vm, "affiche": "", "etat": "Erreur", "erreur": str(erreur)} for n in noms]
    return {"services": sortie}


def redemarrer_service(d):
    nom, vm = str(d.get("nom") or ""), str(d.get("vm") or "")
    r = reglages()
    s = next((x for x in r["services"] if x["nom"].lower() == nom.lower() and x["vm"].lower() == vm.lower()), None)
    if not s:
        raise ErreurParc("Ce service ne fait pas partie de la liste des réglages.")
    return executer(CORPS_REDEMARRER_SERVICE, {"nom": s["nom"]}, vm=s["vm"], r=r, delai=DELAI_LONG)


def redemarrer_serveur(d):
    """Redémarre le serveur dans deux minutes, si le nom retapé est le bon."""
    etat = _lire()["etat"] or {}
    tape = str(d.get("nom") or "").strip()
    if not etat.get("nom") or tape.upper() != str(etat["nom"]).upper():
        raise ErreurParc("Le nom tapé ne correspond pas au serveur : rien n'a été fait.")
    message = "Redémarrage demandé depuis Mes outils" if config.langue() != "en" else "Restart requested from Mes outils"
    try:
        executer(CORPS_REDEMARRER_SERVEUR, {"nom": etat["nom"], "delai": 120, "message": message})
    except ErreurParc as erreur:
        if "NOM_DIFFERENT" in str(erreur):
            raise ErreurParc("Le nom tapé ne correspond pas au serveur : rien n'a été fait.") from None
        raise
    return {"ok": True, "delai": 120}


def annuler_redemarrage(_d=None):
    return executer(CORPS_ANNULER_REDEMARRAGE)


# ---------------------------------------------------------------------------
# Comptes et postes (Active Directory)
# ---------------------------------------------------------------------------
CORPS_COMPTES = r"""
Import-Module ActiveDirectory
function Parent($dn) { [string]($dn -replace '^(?:CN|OU)=(?:[^,\\]|\\.)*,', '') }
$dom = Get-ADDomain
$R = @{ domaine = [string]$dom.DNSRoot; utilisateurs = @(); postes = @(); ous = @() }
$R.utilisateurs = @(Get-ADUser -Filter * -Properties Enabled, LastLogonDate, LockedOut, Description, PasswordLastSet, whenCreated | Sort-Object Name | ForEach-Object {
  @{ sam = [string]$_.SamAccountName; nom = [string]$_.Name; actif = [bool]$_.Enabled; bloque = [bool]$_.LockedOut
     derniere = (D $_.LastLogonDate); mot_de_passe = (D $_.PasswordLastSet); cree = (D $_.whenCreated)
     description = [string]$_.Description; conteneur = (Parent $_.DistinguishedName); protege = ($_.SID.Value -match '-50[0-2]$') } })
$R.postes = @(Get-ADComputer -Filter * -Properties Enabled, LastLogonDate, OperatingSystem, OperatingSystemVersion, IPv4Address, Description, PrimaryGroupID | Sort-Object Name | ForEach-Object {
  @{ sam = [string]$_.SamAccountName; nom = [string]$_.Name; actif = [bool]$_.Enabled; derniere = (D $_.LastLogonDate)
     systeme = [string]$_.OperatingSystem; version = [string]$_.OperatingSystemVersion; ip = [string]$_.IPv4Address
     description = [string]$_.Description; conteneur = (Parent $_.DistinguishedName); protege = ($_.PrimaryGroupID -in 516, 521) } })
$R.ous = @(Get-ADOrganizationalUnit -Filter * | Sort-Object DistinguishedName | ForEach-Object { @{ dn = [string]$_.DistinguishedName; nom = [string]$_.Name } })
$R.ous += @(Get-ADObject -Filter "objectClass -eq 'container' -and Name -eq 'Users'" -SearchBase $dom.DistinguishedName -SearchScope OneLevel | ForEach-Object { @{ dn = [string]$_.DistinguishedName; nom = [string]$_.Name } })
"""

CORPS_ACTIVER = r"""
Import-Module ActiveDirectory
if ($A.type -eq 'poste') { $o = Get-ADComputer -Identity $A.sam -Properties Description, PrimaryGroupID; $protege = $o.PrimaryGroupID -in 516, 521 }
else { $o = Get-ADUser -Identity $A.sam -Properties Description; $protege = $o.SID.Value -match '-50[0-2]$' }
if ($protege) { throw 'COMPTE_PROTEGE' }
$desc = [string]$o.Description -replace '^\[(Désactivé le|Disabled on) [^\]]{1,20}\] ?', ''
if ($A.actif) { Enable-ADAccount -Identity $o } else { Disable-ADAccount -Identity $o; $desc = ('[' + [string]$A.marque + '] ' + $desc).Trim() }
if ($desc) { Set-ADObject -Identity $o.DistinguishedName -Replace @{ description = $desc } } else { Set-ADObject -Identity $o.DistinguishedName -Clear description }
$R = @{ ok = $true; description = $desc }
"""

CORPS_DEVERROUILLER = r"""
Import-Module ActiveDirectory
Unlock-ADAccount -Identity $A.sam
$R = @{ ok = $true }
"""

CORPS_MOT_DE_PASSE = r"""
Import-Module ActiveDirectory
$o = Get-ADUser -Identity $A.sam
if ($o.SID.Value -match '-50[0-2]$') { throw 'COMPTE_PROTEGE' }
Set-ADAccountPassword -Identity $o -Reset -NewPassword (ConvertTo-SecureString ([string]$A.mdp) -AsPlainText -Force)
if ($A.changer) { Set-ADUser -Identity $o -ChangePasswordAtLogon $true }
if ($A.deverrouiller) { Unlock-ADAccount -Identity $o }
$R = @{ ok = $true }
"""

CORPS_CREER = r"""
Import-Module ActiveDirectory
$dom = Get-ADDomain
$nom = ([string]$A.prenom + ' ' + [string]$A.nom).Trim()
$p = @{ Name = $nom; DisplayName = $nom; SamAccountName = [string]$A.sam; UserPrincipalName = ([string]$A.sam + '@' + $dom.DNSRoot)
        Path = [string]$A.ou; Enabled = $true; ChangePasswordAtLogon = [bool]$A.changer
        AccountPassword = (ConvertTo-SecureString ([string]$A.mdp) -AsPlainText -Force) }
if ($A.prenom) { $p.GivenName = [string]$A.prenom }
if ($A.nom) { $p.Surname = [string]$A.nom }
if ($A.description) { $p.Description = [string]$A.description }
New-ADUser @p
$R = @{ ok = $true; sam = [string]$A.sam }
"""


def _executer_annuaire(corps, args=None, delai=DELAI):
    r = reglages()
    try:
        return executer(corps, args, vm=_vm_annuaire(r), r=r, delai=delai)
    except ErreurParc as erreur:
        if "COMPTE_PROTEGE" in str(erreur):
            raise ErreurParc("Compte protégé (administrateur intégré, invité, krbtgt ou contrôleur de domaine) : rien n'a été fait.") from None
        raise


def _sam(valeur):
    sam = str(valeur or "").strip()
    if not RE_SAM.match(sam):
        raise ErreurParc("Identifiant invalide (lettres, chiffres, . _ -, 20 caractères au plus).")
    return sam


def _verifier_pas_compte_admin(sam):
    """Le compte qui sert à se connecter aux VM ne peut pas être désactivé
    ni changé d'ici : on se couperait l'accès."""
    compte = reglages()["vm_compte"]
    court = re.split(r"[\\@]", compte)[1 if "\\" in compte else 0] if compte else ""
    if court and court.lower() == sam.lower():
        raise ErreurParc("C'est le compte qui sert à gérer le serveur : changez-le depuis le serveur lui-même.")


def _mot_de_passe(valeur):
    mdp = str(valeur or "")
    if not mdp:
        raise ErreurParc("Saisissez le nouveau mot de passe.")
    if len(mdp) > 128 or any(ord(c) < 32 for c in mdp):
        raise ErreurParc("Mot de passe invalide.")
    return mdp


def comptes(_d=None):
    return _executer_annuaire(CORPS_COMPTES, delai=DELAI_LONG)


def activer(d):
    sam = _sam(d.get("sam"))
    genre = "poste" if d.get("type") == "poste" else "utilisateur"
    actif = bool(d.get("actif"))
    if genre == "utilisateur" and not actif:
        _verifier_pas_compte_admin(sam)
    marque = _texte("Désactivé le {date}", date=maintenant().strftime("%d/%m/%Y"))
    return _executer_annuaire(CORPS_ACTIVER, {"type": genre, "sam": sam, "actif": actif, "marque": marque})


def deverrouiller(d):
    return _executer_annuaire(CORPS_DEVERROUILLER, {"sam": _sam(d.get("sam"))})


def changer_mot_de_passe(d):
    sam = _sam(d.get("sam"))
    _verifier_pas_compte_admin(sam)
    return _executer_annuaire(CORPS_MOT_DE_PASSE, {"sam": sam, "mdp": _mot_de_passe(d.get("mot_de_passe")),
                                                   "changer": bool(d.get("changer", True)),
                                                   "deverrouiller": bool(d.get("deverrouiller", True))})


def creer_compte(d):
    prenom = str(d.get("prenom") or "").strip()
    nom = str(d.get("nom") or "").strip()
    if not nom and not prenom:
        raise ErreurParc("Saisissez le nom de la personne.")
    for valeur in (prenom, nom):
        if valeur and not RE_NOM_PERSONNE.match(valeur):
            raise ErreurParc("Nom ou prénom invalide (caractères spéciaux interdits).")
    description = str(d.get("description") or "").strip()
    if len(description) > 200 or any(ord(c) < 32 for c in description):
        raise ErreurParc("Description trop longue.")
    ou = str(d.get("ou") or "").strip()
    if not RE_DN.match(ou):
        raise ErreurParc("Choisissez l'emplacement du compte (unité d'organisation).")
    return _executer_annuaire(CORPS_CREER, {"prenom": prenom, "nom": nom, "sam": _sam(d.get("sam")), "ou": ou,
                                            "description": description, "changer": bool(d.get("changer", True)),
                                            "mdp": _mot_de_passe(d.get("mot_de_passe"))})


# ---------------------------------------------------------------------------
# Sites bloqués (stratégie de groupe « Utilisateur »)
# ---------------------------------------------------------------------------
CORPS_SITES = r"""
Import-Module GroupPolicy
Import-Module ActiveDirectory
$g = Get-GPO -Name $A.gpo
function Valeurs($k) { try { @(Get-GPRegistryValue -Guid $g.Id -Key $k -ErrorAction Stop | Where-Object { $_.ValueName -match '^\d+$' } | Sort-Object { [int]$_.ValueName } | ForEach-Object { ([string]$_.Value).TrimEnd([char]0) }) } catch { @() } }
$liste = @(Valeurs $A.cles[0])
if (-not $liste.Count) { $liste = @(Valeurs $A.cles[1]) }
$liens = @()
$dom = Get-ADDomain
foreach ($c in @($dom.DistinguishedName) + @(Get-ADOrganizationalUnit -Filter * | ForEach-Object { $_.DistinguishedName })) {
  if ((Get-GPInheritance -Target $c).GpoLinks | Where-Object { $_.GpoId -eq $g.Id -and $_.Enabled }) { $liens += [string]$c }
}
$R = @{ gpo = [string]$g.DisplayName; etat = [string]$g.GpoStatus; modifiee = (D $g.ModificationTime); domaines = $liste; liens = $liens }
"""

CORPS_SITES_ECRIRE = r"""
Import-Module GroupPolicy
$g = Get-GPO -Name $A.gpo
function Essayer([scriptblock]$b) { for ($i = 1; $i -le 6; $i++) { try { & $b; return } catch { if ($i -eq 6) { throw }; Start-Sleep -Milliseconds (500 * $i) } } }
function Existantes($k) { $h = @{}; try { Get-GPRegistryValue -Guid $g.Id -Key $k -ErrorAction Stop | Where-Object { $_.ValueName -match '^\d+$' } | ForEach-Object { $h[[string]$_.ValueName] = ([string]$_.Value).TrimEnd([char]0) } } catch { }; $h }
function Poser($k, $valeurs) {
  $avant = Existantes $k
  $i = 1
  foreach ($v in $valeurs) { $n = [string]$i; if ($avant[$n] -ne $v) { Essayer { Set-GPRegistryValue -Guid $g.Id -Key $k -ValueName $n -Type String -Value $v | Out-Null } }; $i++ }
  foreach ($n in @($avant.Keys)) { if ([int]$n -gt @($valeurs).Count) { Essayer { Remove-GPRegistryValue -Guid $g.Id -Key $k -ValueName $n | Out-Null } } }
}
$d = @($A.domaines)
foreach ($k in @($A.cles)) { Poser $k $d }
Poser $A.firefox @(foreach ($s in $d) { "*://$s/*"; "*://*.$s/*" })
$R = @{ ok = $true; nombre = $d.Count }
"""


def nettoyer_domaine(texte):
    """« https://www.YouTube.com/watch?v=… » → « youtube.com »."""
    t = str(texte or "").strip().lower()
    t = re.sub(r"^[a-z][a-z0-9+.\-]*://", "", t)
    t = re.split(r"[/?#:]", t)[0].strip(".")
    if t.startswith("*."):
        t = t[2:]
    if t.startswith("www."):
        t = t[4:]
    if not RE_DOMAINE.match(t):
        raise ErreurParc(f"Adresse de site invalide : {texte}")
    return t


def _gpo():
    gpo = reglages()["gpo"]
    if not gpo:
        raise ErreurParc("Indiquez la stratégie de groupe des sites bloqués dans les réglages.")
    return gpo


def sites(_d=None):
    return _executer_annuaire(CORPS_SITES, {"gpo": _gpo(), "cles": CLES_NAVIGATEURS}, delai=DELAI_LONG)


def enregistrer_sites(d):
    liste = d.get("domaines")
    if not isinstance(liste, list):
        raise ErreurParc("Liste de sites attendue.")
    domaines = []
    for x in liste:
        dom = nettoyer_domaine(x)
        if dom not in domaines:
            domaines.append(dom)
    if len(domaines) > MAX_SITES:
        raise ErreurParc(f"Trop de sites (au plus {MAX_SITES}).")
    # L'ordre reçu est gardé : une liste inchangée ne réécrit rien.
    r = _executer_annuaire(CORPS_SITES_ECRIRE, {"gpo": _gpo(), "domaines": domaines, "cles": CLES_NAVIGATEURS,
                                                "firefox": CLE_FIREFOX}, delai=DELAI_LONG * 2)
    return {"ok": True, "nombre": r.get("nombre", len(domaines)), "domaines": domaines}


# ---------------------------------------------------------------------------
# Essai de connexion
# ---------------------------------------------------------------------------
CORPS_TESTER = r"""
$R = @{ nom = $env:COMPUTERNAME; annuaire = [bool](Get-Module -ListAvailable ActiveDirectory); strategies = [bool](Get-Module -ListAvailable GroupPolicy) }
"""


def tester(_d=None):
    """Vérifie la connexion au serveur, puis à la VM de l'annuaire."""
    r = reglages()
    hote = executer(CORPS_TESTER, r=r)
    resultat = {"serveur": hote.get("nom", ""), "annuaire": None, "erreur_annuaire": ""}
    if r["vm_annuaire"] or r["vm_compte"]:
        try:
            vm = executer(CORPS_TESTER, vm=_vm_annuaire(r), r=r)
            resultat["annuaire"] = vm.get("nom", "") if vm.get("annuaire") else ""
            if not vm.get("annuaire"):
                resultat["erreur_annuaire"] = "Le module Active Directory est absent de cette machine."
        except ErreurParc as erreur:
            resultat["erreur_annuaire"] = str(erreur)
    elif hote.get("annuaire"):
        resultat["annuaire"] = hote.get("nom", "")
    return resultat


ROUTES = {
    "etat": etat_complet,
    "actualiser": actualiser,
    "reglages": lire_reglages,
    "reglages/enregistrer": enregistrer_reglages,
    "reglages/oublier": oublier_mot_de_passe,
    "tester": tester,
    "taches/disponibles": taches_disponibles,
    "tache/lancer": lancer_tache,
    "tache/journal": journal_tache,
    "services": services,
    "service/redemarrer": redemarrer_service,
    "serveur/redemarrer": redemarrer_serveur,
    "serveur/annuler": annuler_redemarrage,
    "comptes": comptes,
    "compte/activer": activer,
    "compte/deverrouiller": deverrouiller,
    "compte/mot_de_passe": changer_mot_de_passe,
    "compte/creer": creer_compte,
    "sites": sites,
    "sites/enregistrer": enregistrer_sites,
}
