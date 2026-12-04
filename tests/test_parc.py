# -*- coding: utf-8 -*-
"""Tests de l'application « Parc Windows » (parc.py). ssh n'est jamais lancé
pour de vrai : subprocess.run est remplacé par un faux serveur qui lit le
script PowerShell et les valeurs envoyées, et rend une réponse préparée. Le
coffre de Windows est simulé lui aussi."""
import base64
import datetime
import json
import os
import subprocess
import unittest
from unittest import mock

from aide import ConfigTemporaire, ServeurTest

import config  # noqa: E402
import parc  # noqa: E402

MAINTENANT = datetime.datetime(2026, 3, 10, 9, 0)
REGLAGES = {"serveur": "serveur-test", "vm_compte": "EXEMPLE\\admin", "vm_annuaire": "DC01",
            "taches": [{"nom": "Sauvegarde", "journal": "C:\\Sauvegarde\\log"}, {"nom": "Copie", "journal": ""}],
            "services": [{"nom": "Spooler", "vm": ""}, {"nom": "SQLSERVERAGENT", "vm": "SQL01"}],
            "gpo": "Sites bloqués", "source_evenements": "ControleRAID", "seuil_disque": 10, "intervalle": 60}
SECRET = "Mot-de-passe-VM!42"


def reponse(valeur=None, ok=True, erreur=""):
    corps = {"ok": True, "r": valeur} if ok else {"ok": False, "erreur": erreur}
    code = base64.b64encode(json.dumps(corps).encode("utf-8")).decode("ascii")
    return subprocess.CompletedProcess([], 0, stdout="#< CLIXML\r\n<<PARC:" + code + ":PARC>>\r\n", stderr="")


class FauxServeur:
    """Remplace subprocess.run : garde chaque appel (commande, script, valeurs)."""

    def __init__(self, *reponses):
        self.reponses = list(reponses)
        self.appels = []

    def __call__(self, commande, input=None, **options):
        script = base64.b64decode(commande[-1].split()[-1]).decode("utf-16-le")
        charge = json.loads(base64.b64decode(input.strip().split(":")[-1]).decode("utf-8"))
        self.appels.append({"commande": commande, "script": script, "charge": charge, "args": json.loads(charge["a"]),
                            "entree": input})
        r = self.reponses.pop(0) if self.reponses else reponse({})
        if isinstance(r, BaseException):
            raise r
        return r


def etat_type(**autres):
    e = {"nom": "SRV01", "systeme": "Windows Server 2019", "demarre": "2026-03-01 08:00", "hyperv": True,
         "disques": [{"lettre": "C", "nom": "", "taille": 100 * 2**30, "libre": 40 * 2**30, "sante": "Healthy"}],
         "vms": [{"nom": "DC01", "etat": "Running", "memoire": 4 * 2**30, "duree": 3600, "processeur": 1}],
         "taches": [{"nom": "Sauvegarde", "trouvee": True, "etat": "Ready", "derniere": "2026-03-09 21:00", "resultat": 0,
                     "prochaine": "2026-03-10 21:00"}],
         "evenement": {"date": "2026-03-10 07:00", "niveau": 4, "id": 1000, "message": "OK"}}
    e.update(autres)
    return e


class Base(unittest.TestCase):
    def setUp(self):
        self.cfg = ConfigTemporaire({"outils": [], "parc": dict(REGLAGES)})
        self.cfg.__enter__()
        self.patchs = [mock.patch.object(parc, "maintenant", return_value=MAINTENANT),
                       mock.patch.object(parc.systeme, "secret_lire", return_value=SECRET),
                       mock.patch.object(parc.ssh_cles, "lister", return_value=[])]
        for p in self.patchs:
            p.start()

    def tearDown(self):
        for p in self.patchs:
            p.stop()
        self.cfg.__exit__(None, None, None)

    def serveur(self, *reponses):
        faux = FauxServeur(*reponses)
        p = mock.patch.object(parc.subprocess, "run", side_effect=faux)
        p.start()
        self.addCleanup(p.stop)
        return faux


class TestExecution(Base):
    def test_valeurs_et_secret_hors_de_la_ligne_de_commande(self):
        faux = self.serveur(reponse({"ok": True}))
        parc.changer_mot_de_passe({"sam": "jdupont", "mot_de_passe": "Nouveau#Mdp2026", "changer": True})
        appel = faux.appels[0]
        ligne = " ".join(appel["commande"])
        self.assertNotIn(SECRET, ligne, "le mot de passe des VM ne doit jamais être sur la ligne de commande")
        self.assertNotIn("Nouveau#Mdp2026", ligne + appel["script"], "le nouveau mot de passe ne doit pas être dans le script")
        self.assertNotIn("jdupont", appel["script"], "les valeurs de la page ne sont jamais écrites dans le script")
        self.assertEqual(appel["args"]["mdp"], "Nouveau#Mdp2026")
        self.assertEqual(appel["charge"]["s"], SECRET)
        self.assertEqual(appel["charge"]["v"], "DC01", "l'annuaire est dans la VM choisie")
        self.assertIn("Invoke-Command -VMName", appel["script"])
        self.assertTrue(appel["entree"].startswith("X:"), "préfixe contre un éventuel BOM sur l'entrée")
        self.assertIn("BatchMode=yes", appel["commande"])
        self.assertEqual(appel["commande"][-2], "serveur-test")

    def test_script_local_sans_powershell_direct(self):
        faux = self.serveur(reponse({"taches": []}))
        parc.taches_disponibles()
        self.assertNotIn("Invoke-Command", faux.appels[0]["script"])
        self.assertEqual(faux.appels[0]["charge"]["s"], "", "aucun secret pour une demande sur le serveur lui-même")

    def test_variables_de_l_enveloppe_distinctes(self):
        """PowerShell ne distingue pas majuscules et minuscules : l'enveloppe
        ne doit pas réutiliser un nom de variable du corps."""
        script = parc.script_complet("$R = @{ a = 1 }")
        for nom in ("$J ", "$j ", "$P ", "$c "):
            self.assertNotIn(nom + "=", script, f"variable {nom.strip()} ambiguë dans l'enveloppe")

    def test_erreur_distante_traduite(self):
        self.serveur(reponse(ok=False, erreur="The password does not meet the length, complexity, or history requirement of the domain."))
        with self.assertRaises(parc.ErreurParc) as e:
            parc.changer_mot_de_passe({"sam": "jdupont", "mot_de_passe": "court"})
        self.assertIn("règles du domaine", str(e.exception))

    def test_erreur_ssh(self):
        self.serveur(subprocess.CompletedProcess([], 255, stdout="", stderr="user@h: Permission denied (publickey)."))
        with self.assertRaises(parc.ErreurParc) as e:
            parc.taches_disponibles()
        self.assertIn("Connexion refusée", str(e.exception))

    def test_delai_depasse(self):
        self.serveur(subprocess.TimeoutExpired("ssh", 5))
        with self.assertRaises(parc.ErreurParc):
            parc.taches_disponibles()

    def test_sans_serveur(self):
        config.modifier_section("parc", serveur="")
        with self.assertRaises(parc.ErreurParc):
            parc.taches_disponibles()

    def test_sans_mot_de_passe_vm(self):
        self.serveur()
        with mock.patch.object(parc.systeme, "secret_lire", return_value=None):
            with self.assertRaises(parc.ErreurParc) as e:
                parc.comptes()
        self.assertIn("Mot de passe du compte", str(e.exception))

    def test_reponse_accentuee(self):
        self.serveur(reponse({"taches": [{"nom": "Vérification", "etat": "Ready", "description": "Met à jour"}]}))
        self.assertEqual(parc.taches_disponibles()["taches"][0]["nom"], "Vérification")


class TestReglages(Base):
    def test_mot_de_passe_au_coffre_jamais_dans_le_fichier(self):
        with mock.patch.object(parc.systeme, "secret_ecrire", return_value=True) as ecrire:
            r = parc.enregistrer_reglages({**REGLAGES, "mot_de_passe": "Secret-Neuf-1"})
        ecrire.assert_called_once_with("MesOutils:parc:serveur-test:EXEMPLE\\admin", "EXEMPLE\\admin", "Secret-Neuf-1")
        with open(config.FICHIER_OUTILS, encoding="utf-8") as f:
            self.assertNotIn("Secret-Neuf-1", f.read(), "le mot de passe ne doit pas être dans outils.json")
        self.assertTrue(r["mot_de_passe_enregistre"])

    def test_saisies_invalides(self):
        for change in ({"serveur": "srv; rm -rf"}, {"serveur": "-oProxyCommand=x"}, {"intervalle": 5},
                       {"seuil_disque": 80}, {"vm_compte": "a b"}, {"taches": [{"nom": "x", "journal": "relatif\\log"}]},
                       {"services": [{"nom": "a;b", "vm": ""}]}, {"source_evenements": "a$b"}):
            with self.assertRaises(parc.ErreurParc, msg=repr(change)):
                parc.enregistrer_reglages({**REGLAGES, **change})

    def test_listes_nettoyees(self):
        with mock.patch.object(parc.systeme, "secret_ecrire", return_value=True):
            parc.enregistrer_reglages({**REGLAGES, "taches": [{"nom": " Sauvegarde ", "journal": ""}, {"nom": "sauvegarde"}, {"nom": ""}],
                                       "services": ["Spooler", {"nom": "spooler", "vm": ""}]})
        r = parc.reglages()
        self.assertEqual(r["taches"], [{"nom": "Sauvegarde", "journal": ""}], "doublons et lignes vides retirés")
        self.assertEqual(r["services"], [{"nom": "Spooler", "vm": ""}])

    def test_changement_de_compte_oublie_l_ancien_mot_de_passe(self):
        with mock.patch.object(parc.systeme, "secret_supprimer") as supprimer:
            parc.enregistrer_reglages({**REGLAGES, "vm_compte": "EXEMPLE\\autre"})
        supprimer.assert_called_once_with("MesOutils:parc:serveur-test:EXEMPLE\\admin")


class TestTableauEtAlertes(Base):
    def test_actualiser_garde_l_etat(self):
        faux = self.serveur(reponse(etat_type()))
        r = parc.actualiser()
        self.assertEqual(r["etat"]["nom"], "SRV01")
        self.assertEqual(r["problemes"], [])
        self.assertEqual(faux.appels[0]["args"], {"taches": ["Sauvegarde", "Copie"], "source": "ControleRAID"})
        self.assertEqual(parc.etat_complet()["etat"]["date"], "2026-03-10 09:00", "l'état est gardé pour la bulle")

    def test_problemes(self):
        e = etat_type(
            disques=[{"lettre": "E", "nom": "USB", "taille": 1000 * 2**30, "libre": 50 * 2**30}],
            taches=[{"nom": "Sauvegarde", "trouvee": True, "derniere": "2026-03-09 21:00", "resultat": 1},
                    {"nom": "Copie", "trouvee": True, "derniere": "", "resultat": parc.TACHE_JAMAIS}],
            evenement={"date": "2026-03-10 07:00", "niveau": 2, "id": 2000, "message": "Disque 252:3 : état UBad"})
        e["date"] = "2026-03-10 09:00"
        genres = sorted(p["genre"] for p in parc.problemes(e))
        self.assertEqual(genres, ["disque", "raid", "tache"], "disque sous 10 %, RAID en erreur, tâche en échec (pas « jamais lancée »)")

    def test_controle_raid_trop_ancien(self):
        e = etat_type(evenement={"date": "2026-03-07 07:00", "niveau": 4, "id": 1000, "message": "OK"})
        e["date"] = "2026-03-10 09:00"
        self.assertEqual([p["genre"] for p in parc.problemes(e)], ["raid"])

    def test_alertes_de_la_bulle(self):
        self.serveur(reponse(etat_type(taches=[{"nom": "Sauvegarde", "trouvee": True, "derniere": "2026-03-09 21:00", "resultat": 0x80070005}])))
        parc.actualiser()
        with mock.patch.object(parc.threading, "Thread") as fil:
            dues = parc.alertes_dues()
        fil.assert_not_called()  # relevé de moins d'une heure : pas de nouvel essai
        self.assertEqual(len(dues), 1)
        self.assertEqual(dues[0]["titre"], "Tâche en échec : Sauvegarde")
        self.assertIn("0x80070005", dues[0]["detail"])
        self.assertTrue(parc.marquer_alerte(dues[0]["id"]))
        with mock.patch.object(parc.threading, "Thread"):
            self.assertEqual(parc.alertes_dues(), [], "une alerte vue ne revient pas")

    def test_releve_en_arriere_plan_quand_l_intervalle_est_passe(self):
        with mock.patch.object(parc.threading, "Thread") as fil:
            parc.alertes_dues()
        fil.assert_called_once()
        config.modifier_section("parc", intervalle=0)
        with mock.patch.object(parc.threading, "Thread") as fil:
            parc.alertes_dues()
        fil.assert_not_called()

    def test_vm_arretee_et_serveur_injoignable(self):
        self.serveur(reponse(etat_type()), reponse(etat_type(vms=[{"nom": "DC01", "etat": "Off"}])),
                     subprocess.CompletedProcess([], 255, "", "ssh: connect to host x: Connection timed out"),
                     subprocess.CompletedProcess([], 255, "", "ssh: connect to host x: Connection timed out"),
                     subprocess.CompletedProcess([], 255, "", "ssh: connect to host x: Connection timed out"))
        parc.actualiser()
        parc.actualiser()
        for _ in range(3):
            with self.assertRaises(parc.ErreurParc):
                parc.actualiser()
        with mock.patch.object(parc.threading, "Thread"):
            titres = [a["titre"] for a in parc.alertes_dues()]
        self.assertIn("Machine virtuelle arrêtée : DC01", titres)
        self.assertIn("Serveur injoignable : serveur-test", titres)

    def test_alertes_en_anglais(self):
        config.modifier(langue="en")
        self.serveur(reponse(etat_type(disques=[{"lettre": "D", "nom": "", "taille": 100, "libre": 1}])))
        parc.actualiser()
        with mock.patch.object(parc.threading, "Thread"):
            self.assertEqual(parc.alertes_dues()[0]["titre"], "Drive D: almost full")


class TestActions(Base):
    def test_tache_hors_liste_refusee(self):
        faux = self.serveur()
        with self.assertRaises(parc.ErreurParc):
            parc.lancer_tache({"nom": "Autre tâche"})
        self.assertEqual(faux.appels, [], "rien n'est envoyé au serveur")

    def test_lancer_et_journal(self):
        faux = self.serveur(reponse({"ok": True}), reponse({"fichier": "C:\\Sauvegarde\\log\\a.log", "lignes": ["OK"]}))
        parc.lancer_tache({"nom": "sauvegarde"})
        self.assertEqual(faux.appels[0]["args"], {"nom": "Sauvegarde"})
        self.assertEqual(parc.journal_tache({"nom": "Sauvegarde"})["lignes"], ["OK"])
        self.assertEqual(faux.appels[1]["args"], {"chemin": "C:\\Sauvegarde\\log"}, "le chemin vient des réglages, pas de la page")
        with self.assertRaises(parc.ErreurParc):
            parc.journal_tache({"nom": "Copie"})  # pas de journal indiqué

    def test_services_par_machine(self):
        faux = self.serveur(reponse({"services": [{"nom": "Spooler", "affiche": "Spouleur", "etat": "Running"}]}),
                            reponse(ok=False, erreur="The credential is invalid."))
        r = parc.services()["services"]
        self.assertEqual([(s["nom"], s["etat"]) for s in r], [("Spooler", "Running"), ("SQLSERVERAGENT", "Erreur")])
        self.assertEqual(faux.appels[1]["charge"]["v"], "SQL01")
        self.assertIn("refusé", r[1]["erreur"])

    def test_service_hors_liste_refuse(self):
        faux = self.serveur()
        with self.assertRaises(parc.ErreurParc):
            parc.redemarrer_service({"nom": "WinRM", "vm": ""})
        with self.assertRaises(parc.ErreurParc):
            parc.redemarrer_service({"nom": "Spooler", "vm": "SQL01"})  # pas dans cette VM
        self.assertEqual(faux.appels, [])

    def test_redemarrage_avec_le_bon_nom_seulement(self):
        faux = self.serveur(reponse(etat_type()), reponse({"ok": True}))
        parc.actualiser()
        with self.assertRaises(parc.ErreurParc):
            parc.redemarrer_serveur({"nom": "AUTRE"})
        self.assertEqual(len(faux.appels), 1, "un mauvais nom n'envoie rien")
        self.assertEqual(parc.redemarrer_serveur({"nom": " srv01 "})["delai"], 120)
        self.assertEqual(faux.appels[1]["args"]["nom"], "SRV01")
        self.assertIn("shutdown.exe /r", faux.appels[1]["script"])

    def test_redemarrage_sans_releve(self):
        self.serveur()
        with self.assertRaises(parc.ErreurParc):
            parc.redemarrer_serveur({"nom": "SRV01"})


class TestComptes(Base):
    def test_compte_d_administration_protege(self):
        faux = self.serveur()
        with self.assertRaises(parc.ErreurParc):
            parc.activer({"sam": "admin", "type": "utilisateur", "actif": False})
        with self.assertRaises(parc.ErreurParc):
            parc.changer_mot_de_passe({"sam": "ADMIN", "mot_de_passe": "x"})
        self.assertEqual(faux.appels, [])

    def test_compte_protege_cote_serveur(self):
        self.serveur(reponse(ok=False, erreur="COMPTE_PROTEGE"))
        with self.assertRaises(parc.ErreurParc) as e:
            parc.activer({"sam": "krbtgt", "type": "utilisateur", "actif": False})
        self.assertIn("Compte protégé", str(e.exception))

    def test_desactiver_date_dans_la_description(self):
        faux = self.serveur(reponse({"ok": True, "description": "[Désactivé le 10/03/2026] Stagiaire"}))
        parc.activer({"sam": "jdupont", "type": "utilisateur", "actif": False})
        self.assertEqual(faux.appels[0]["args"], {"type": "utilisateur", "sam": "jdupont", "actif": False,
                                                  "marque": "Désactivé le 10/03/2026"})

    def test_identifiants_invalides(self):
        self.serveur()
        for sam in ("", "a b", "x" * 21, "-a", "a;b", "a'b"):
            with self.assertRaises(parc.ErreurParc, msg=sam):
                parc.deverrouiller({"sam": sam})

    def test_creer_compte(self):
        faux = self.serveur(reponse({"ok": True, "sam": "jdupont"}))
        parc.creer_compte({"prenom": "Jeanne", "nom": "Dupont", "sam": "jdupont", "ou": "OU=Ventes,DC=exemple,DC=local",
                           "mot_de_passe": "Bienvenue#2026", "changer": True})
        args = faux.appels[0]["args"]
        self.assertEqual((args["prenom"], args["nom"], args["ou"], args["changer"]),
                         ("Jeanne", "Dupont", "OU=Ventes,DC=exemple,DC=local", True))
        dossier = config.DONNEES
        for racine, _, fichiers in os.walk(dossier):
            for nom in fichiers:
                with open(os.path.join(racine, nom), encoding="utf-8", errors="replace") as f:
                    self.assertNotIn("Bienvenue#2026", f.read(), "un mot de passe d'utilisateur n'est jamais écrit")

    def test_creer_compte_invalide(self):
        self.serveur()
        base = {"prenom": "Jeanne", "nom": "Dupont", "sam": "jdupont", "ou": "OU=Ventes,DC=exemple,DC=local", "mot_de_passe": "x"}
        for change in ({"prenom": "", "nom": ""}, {"nom": "Du<pont"}, {"ou": "Ventes"}, {"mot_de_passe": ""}, {"sam": "j dupont"}):
            with self.assertRaises(parc.ErreurParc, msg=repr(change)):
                parc.creer_compte({**base, **change})


class TestSites(Base):
    def test_nettoyer_domaine(self):
        for texte, attendu in (("https://www.YouTube.com/watch?v=1", "youtube.com"), ("*.tiktok.com", "tiktok.com"),
                               ("m.facebook.com:443", "m.facebook.com"), ("bet261.mg", "bet261.mg")):
            self.assertEqual(parc.nettoyer_domaine(texte), attendu)
        for texte in ("", "youtube", "a b.com", "exemple.com\\x", "<script>.com"):
            with self.assertRaises(parc.ErreurParc, msg=texte):
                parc.nettoyer_domaine(texte)

    def test_enregistrer(self):
        faux = self.serveur(reponse({"ok": True, "nombre": 2}))
        r = parc.enregistrer_sites({"domaines": ["youtube.com", "https://www.youtube.com/", "netflix.com"]})
        self.assertEqual(r["domaines"], ["youtube.com", "netflix.com"], "doublons retirés, ordre gardé")
        args = faux.appels[0]["args"]
        self.assertEqual(args["gpo"], "Sites bloqués")
        self.assertEqual(args["cles"], parc.CLES_NAVIGATEURS)
        self.assertIn("Firefox", args["firefox"])

    def test_sans_strategie(self):
        config.modifier_section("parc", gpo="")
        with self.assertRaises(parc.ErreurParc):
            parc.sites()


class TestRoutes(ServeurTest):
    def test_etat_sans_reglages(self):
        with ConfigTemporaire({"outils": []}):
            statut, r = self.post("/api/parc/etat", {})
            self.assertEqual(statut, 200)
            self.assertFalse(r["configure"])
            statut, r = self.post("/api/parc/actualiser", {})
            self.assertEqual(statut, 400)
            self.assertIn("serveur", r["erreur"])


if __name__ == "__main__":
    unittest.main()
