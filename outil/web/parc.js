"use strict";
/* Application « Parc Windows » (voir parc.py) : un serveur Windows suivi par
   SSH (disques, RAID, machines virtuelles, tâches planifiées), les comptes et
   postes de son domaine, quelques actions sur le serveur et la liste des
   sites bloqués d'une stratégie de groupe. Les mots de passe saisis partent
   au serveur local une seule fois ; ils ne sont ni gardés ni réaffichés. */
(() => {
  I18N.ajouter({
    "Parc Windows": "Windows fleet",
    "Suivre un serveur Windows et son domaine : disques, RAID, machines virtuelles, sauvegardes, comptes, postes et sites bloqués.":
      "Monitor a Windows server and its domain: drives, RAID, virtual machines, backups, accounts, computers and blocked sites.",
    "Tableau de bord": "Dashboard",
    "Comptes et postes": "Accounts and computers",
    "Actions": "Actions",
    "Sites bloqués": "Blocked sites",
    "Actualiser": "Refresh",
    "Réglages": "Settings",
    "Relevé {quand}": "Checked {quand}",
    "Jamais relevé": "Never checked",
    "à l'instant": "just now",
    "il y a {n} min": "{n} min ago",
    "il y a {n} h": "{n} h ago",
    "le {date}": "on {date}",
    "Relevé en cours…": "Checking…",
    "Chargement…": "Loading…",
    "Choisir le serveur": "Choose the server",
    "Suivez un serveur Windows depuis ce PC": "Monitor a Windows server from this PC",
    "Le serveur doit accepter SSH avec une clé (application « SSH »). Mes outils y lit l'état des disques, du RAID, des machines virtuelles et des tâches planifiées, et vous prévient par la bulle en cas de problème.":
      "The server must accept SSH with a key (“SSH” app). Mes outils reads the state of its drives, RAID, virtual machines and scheduled tasks, and warns you through the bubble when something goes wrong.",
    "Cliquez sur « Actualiser » pour relever l'état du serveur.": "Click “Refresh” to check the server.",
    "Dernier essai échoué : {erreur}": "Last attempt failed: {erreur}",
    "Démarré le {date}": "Started on {date}",
    "Points à surveiller": "Needs attention",
    "{n} point à surveiller": "{n} item needs attention",
    "{n} points à surveiller": "{n} items need attention",
    "Tout va bien": "All good",
    "Disques": "Drives",
    "{libre} libres sur {taille}": "{libre} free out of {taille}",
    "Machines virtuelles": "Virtual machines",
    "Aucune machine virtuelle.": "No virtual machine.",
    "Hyper-V n'est pas installé sur ce serveur.": "Hyper-V is not installed on this server.",
    "En marche": "Running", "Arrêtée": "Off", "En pause": "Paused", "Enregistrée": "Saved",
    "depuis {duree}": "for {duree}",
    "{n} j": "{n} d",
    "{n} h {m} min": "{n} h {m} min",
    "{memoire} de mémoire": "{memoire} of memory",
    "Tâches suivies": "Monitored tasks",
    "Aucune tâche suivie : ajoutez-en dans les réglages.": "No monitored task: add some in the settings.",
    "Réussie": "Succeeded", "Jamais lancée": "Never run", "Tâche introuvable": "Task not found",
    "Échec": "Failed",
    "Code {code}": "Code {code}",
    "Dernier passage le {date}": "Last run on {date}",
    "Prochain le {date}": "Next on {date}",
    "Contrôle du RAID": "RAID check",
    "Aucun contrôle trouvé dans le journal.": "No check found in the log.",
    "Indiquez la source d'événements de votre contrôle du RAID dans les réglages.": "Enter the event source of your RAID check in the settings.",
    "Problème": "Problem", "Avertissement": "Warning", "OK": "OK",
    // Comptes et postes
    "Utilisateurs": "Users",
    "Postes": "Computers",
    "Rechercher…": "Search…",
    "Comptes désactivés": "Disabled accounts",
    "Nouveau compte": "New account",
    "Activé": "Enabled", "Désactivé": "Disabled", "Bloqué": "Locked out",
    "Aucun compte trouvé.": "No account found.",
    "Jamais connecté": "Never logged on",
    "Connexion le {date}": "Logged on {date}",
    "Inactif depuis {n} jours": "Inactive for {n} days",
    "Compte protégé": "Protected account",
    "Déverrouiller": "Unlock",
    "Nouveau mot de passe": "New password",
    "Activer le compte": "Enable account",
    "Désactiver le compte": "Disable account",
    "Désactiver « {nom} » ?": "Disable “{nom}”?",
    "La personne ne pourra plus se connecter. La date est ajoutée à la description ; le compte peut être réactivé à tout moment.":
      "The person will no longer be able to log on. The date is added to the description; the account can be enabled again at any time.",
    "Le poste ne pourra plus ouvrir de session sur le domaine. Il peut être réactivé à tout moment.":
      "The computer will no longer be able to log on to the domain. It can be enabled again at any time.",
    "Compte désactivé": "Account disabled",
    "Compte activé": "Account enabled",
    "Compte déverrouillé": "Account unlocked",
    "Mot de passe changé": "Password changed",
    "Compte créé": "Account created",
    "Nouveau mot de passe pour « {nom} »": "New password for “{nom}”",
    "Le mot de passe part au serveur pour cette seule action : il n'est enregistré nulle part.":
      "The password is sent to the server for this action only: it is not stored anywhere.",
    "Mot de passe": "Password",
    "Générer": "Generate",
    "Copier": "Copy",
    "Mot de passe copié": "Password copied",
    "À changer à la prochaine connexion": "Must be changed at next logon",
    "Changer le mot de passe": "Change password",
    "Prénom": "First name", "Nom de famille": "Last name",
    "Identifiant de connexion": "Logon name",
    "Emplacement (unité d'organisation)": "Location (organizational unit)",
    "Description": "Description",
    "Créer le compte": "Create account",
    "Le compte est actif tout de suite. Les stratégies de son emplacement s'appliquent à sa première connexion.":
      "The account is enabled right away. The policies of its location apply at its first logon.",
    // Actions
    "Lancer": "Run",
    "Lancer « {nom} » maintenant ?": "Run “{nom}” now?",
    "La tâche démarre tout de suite sur le serveur, comme à son heure habituelle.": "The task starts right away on the server, as it would at its usual time.",
    "Tâche lancée": "Task started",
    "Journal de « {nom} »": "Log of “{nom}”",
    "Journal vide ou introuvable.": "Empty or missing log.",
    "Modifié le {date}": "Modified on {date}",
    "Fermer": "Close",
    "Services": "Services",
    "Aucun service choisi : ajoutez-en dans les réglages.": "No service chosen: add some in the settings.",
    "Serveur": "Server",
    "Redémarrer": "Restart",
    "Redémarrer le service « {nom} » ?": "Restart the “{nom}” service?",
    "Le service s'arrête quelques secondes, puis repart.": "The service stops for a few seconds, then starts again.",
    "Service redémarré": "Service restarted",
    "Arrêté": "Stopped", "Absent": "Missing", "Erreur": "Error",
    "Redémarrer le serveur": "Restart the server",
    "Toutes les machines virtuelles et les connexions sont coupées pendant le redémarrage.":
      "All virtual machines and connections are cut off during the restart.",
    "Pour confirmer, tapez le nom du serveur : {nom}": "To confirm, type the server name: {nom}",
    "Le serveur redémarre dans deux minutes. Vous pouvez encore annuler.": "The server restarts in two minutes. You can still cancel.",
    "Annuler le redémarrage": "Cancel the restart",
    "Redémarrage annulé": "Restart cancelled",
    "Aucun redémarrage à annuler.": "No restart to cancel.",
    "Actualisez d'abord le tableau de bord.": "Refresh the dashboard first.",
    // Sites bloqués
    "Stratégie de groupe": "Group policy",
    "Appliquée à": "Applied to",
    "Aucune unité d'organisation : la stratégie ne s'applique nulle part.": "No organizational unit: the policy applies nowhere.",
    "Modifiée le {date}": "Modified on {date}",
    "{n} sites": "{n} sites",
    "Ajouter des sites": "Add sites",
    "ex. youtube.com, netflix.com": "e.g. youtube.com, netflix.com",
    "Ajouter": "Add",
    "Retirer": "Remove",
    "Aucun site bloqué.": "No blocked site.",
    "{n} modification(s) à enregistrer": "{n} change(s) to save",
    "Annuler": "Cancel",
    "Enregistrer": "Save",
    "Liste enregistrée : les postes l'appliquent à leur prochaine mise à jour des stratégies (90 minutes au plus).":
      "List saved: computers apply it at their next policy refresh (90 minutes at most).",
    "Bloque aussi les sous-domaines (www, m…) dans Chrome, Edge, Brave et Firefox.": "Also blocks subdomains (www, m…) in Chrome, Edge, Brave and Firefox.",
    "Indiquez la stratégie de groupe des sites bloqués dans les réglages.": "Enter the blocked-sites group policy in the settings.",
    "Déjà dans la liste": "Already in the list",
    // Réglages
    "Réglages du parc": "Fleet settings",
    "Connexion": "Connection",
    "Serveur SSH": "SSH server",
    "Un serveur de l'application « SSH », ou un nom d'hôte de votre fichier ~/.ssh/config.":
      "A server from the “SSH” app, or a host name from your ~/.ssh/config file.",
    "Tester la connexion": "Test the connection",
    "Connexion…": "Connecting…",
    "Serveur joint : {nom}": "Server reached: {nom}",
    "Annuaire joint : {nom}": "Directory reached: {nom}",
    "Machines virtuelles et annuaire": "Virtual machines and directory",
    "Compte d'administration des VM": "VM administration account",
    "Sert à PowerShell Direct, dans les machines virtuelles (annuaire, services).": "Used by PowerShell Direct inside the virtual machines (directory, services).",
    "ex. DOMAINE\\administrateur": "e.g. DOMAIN\\administrator",
    "Mot de passe du compte": "Account password",
    "Enregistré : laisser vide pour le garder": "Saved: leave empty to keep it",
    "Rangé dans le coffre de Windows, jamais dans un fichier.": "Stored in the Windows credential vault, never in a file.",
    "Oublier le mot de passe": "Forget the password",
    "Annuaire (Active Directory)": "Directory (Active Directory)",
    "Le serveur lui-même": "The server itself",
    "Machine virtuelle {nom}": "Virtual machine {nom}",
    "Stratégie des sites bloqués": "Blocked-sites policy",
    "Nom exact de la stratégie de groupe (partie Utilisateur).": "Exact name of the group policy (User part).",
    "Ajouter une tâche": "Add a task",
    "Nom de la tâche": "Task name",
    "Dossier ou fichier du journal (facultatif)": "Log folder or file (optional)",
    "Lire les tâches du serveur": "Read the server's tasks",
    "{n} tâches trouvées": "{n} tasks found",
    "Ajouter un service": "Add a service",
    "Nom du service": "Service name",
    "Où": "Where",
    "Surveillance": "Monitoring",
    "Source d'événements du contrôle du RAID": "Event source of the RAID check",
    "Journal Application. Laisser vide si le serveur n'en a pas.": "Application log. Leave empty if the server has none.",
    "Alerte disque sous (%)": "Drive alert below (%)",
    "Relevé automatique (minutes, 0 : jamais)": "Automatic check (minutes, 0: never)",
    "Réglages enregistrés": "Settings saved",
    "Mot de passe oublié": "Password forgotten",
    "Le serveur ne répond pas : relevé impossible.": "The server is not responding: check impossible.",
    // messages du serveur (parc.py)
    "Choisissez d'abord le serveur dans les réglages.": "Choose the server in the settings first.",
    "Nom de serveur SSH invalide (lettres, chiffres, . _ -).": "Invalid SSH server name (letters, digits, . _ -).",
    "Indiquez le compte d'administration des machines virtuelles dans les réglages.": "Enter the virtual machine administration account in the settings.",
    "Mot de passe du compte d'administration absent : saisissez-le dans les réglages.": "Administration account password missing: enter it in the settings.",
    "Compte invalide (ex. DOMAINE\\administrateur).": "Invalid account (e.g. DOMAIN\\administrator).",
    "Nom de stratégie de groupe invalide.": "Invalid group policy name.",
    "Source d'événements invalide (lettres, chiffres, espaces, . _ -).": "Invalid event source (letters, digits, spaces, . _ -).",
    "Le seuil et l'intervalle doivent être des nombres.": "The threshold and the interval must be numbers.",
    "Le seuil d'alerte des disques doit être entre 1 et 50 %.": "The drive alert threshold must be between 1 and 50%.",
    "L'intervalle doit être entre 15 et 1 440 minutes (0 : jamais).": "The interval must be between 15 and 1,440 minutes (0: never).",
    "Choisissez le serveur et le compte avant le mot de passe.": "Choose the server and the account before the password.",
    "Le mot de passe n'a pas pu être rangé dans le coffre.": "The password could not be stored in the vault.",
    "Demande trop longue pour le serveur.": "Request too long for the server.",
    "Le mot de passe ne respecte pas les règles du domaine (longueur, complexité ou historique).": "The password does not meet the domain rules (length, complexity or history).",
    "Ce nom existe déjà dans l'annuaire.": "This name already exists in the directory.",
    "Compte introuvable dans l'annuaire.": "Account not found in the directory.",
    "Le compte d'administration ou son mot de passe est refusé par la machine virtuelle.": "The administration account or its password is refused by the virtual machine.",
    "Machine virtuelle introuvable sur le serveur.": "Virtual machine not found on the server.",
    "La machine virtuelle n'est pas démarrée.": "The virtual machine is not running.",
    "Le module PowerShell nécessaire n'est pas installé à cet endroit (Active Directory ou GroupPolicy).": "The required PowerShell module is not installed there (Active Directory or GroupPolicy).",
    "Erreur inconnue du serveur.": "Unknown server error.",
    "Le serveur ne répond pas (délai dépassé).": "The server is not responding (timeout).",
    "Le programme ssh est introuvable sur ce PC.": "The ssh program is not found on this PC.",
    "Réponse inattendue du serveur.": "Unexpected response from the server.",
    "Réponse illisible du serveur.": "Unreadable response from the server.",
    "Cette tâche ne fait pas partie des tâches suivies.": "This task is not one of the monitored tasks.",
    "Aucun journal n'est indiqué pour cette tâche (réglages).": "No log is set for this task (settings).",
    "Ce service ne fait pas partie de la liste des réglages.": "This service is not in the settings list.",
    "Le nom tapé ne correspond pas au serveur : rien n'a été fait.": "The typed name does not match the server: nothing was done.",
    "Compte protégé (administrateur intégré, invité, krbtgt ou contrôleur de domaine) : rien n'a été fait.":
      "Protected account (built-in administrator, guest, krbtgt or domain controller): nothing was done.",
    "Identifiant invalide (lettres, chiffres, . _ -, 20 caractères au plus).": "Invalid logon name (letters, digits, . _ -, 20 characters at most).",
    "C'est le compte qui sert à gérer le serveur : changez-le depuis le serveur lui-même.": "This is the account used to manage the server: change it from the server itself.",
    "Saisissez le nouveau mot de passe.": "Enter the new password.",
    "Mot de passe invalide.": "Invalid password.",
    "Saisissez le nom de la personne.": "Enter the person's name.",
    "Nom ou prénom invalide (caractères spéciaux interdits).": "Invalid first or last name (special characters not allowed).",
    "Description trop longue.": "Description too long.",
    "Choisissez l'emplacement du compte (unité d'organisation).": "Choose the account location (organizational unit).",
    "Liste de sites attendue.": "List of sites expected.",
    "Le module Active Directory est absent de cette machine.": "The Active Directory module is missing on this machine.",
  });
  I18N.motifs([
    [/^Nom de tâche invalide : (.+)$/, "Invalid task name: $1"],
    [/^Chemin de journal invalide : (.+)$/, "Invalid log path: $1"],
    [/^Nom de service invalide : (.+)$/, "Invalid service name: $1"],
    [/^Nom de machine virtuelle invalide : (.+)$/, "Invalid virtual machine name: $1"],
    [/^Adresse de site invalide : (.+)$/, "Invalid site address: $1"],
    [/^Trop de sites \(au plus (\d+)\)\.$/, "Too many sites (at most $1)."],
  ]);

  // etat : réponse de /etat ; comptes : de /comptes ; services, sites : idem.
  const P = { vue: "tableau", etat: null, releve: false, comptes: null, liste: "utilisateurs", recherche: "",
    desactives: true, services: null, sites: null, brouillon: null, redemarrage: null };

  const style = document.createElement("style");
  style.textContent = `
    .pc-onglets { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin: 0 0 14px; }
    .pc-onglets .espace { flex: 1; }
    .pc-etat { font-size: 12.5px; color: var(--gris); display: inline-flex; gap: 6px; align-items: center; }
    .pc-resume { display: flex; gap: 8px 18px; flex-wrap: wrap; align-items: center; font-size: 13px; color: var(--doux); margin: 0 0 14px; }
    .pc-resume b { color: var(--encre); font-weight: 600; font-size: 14px; }
    .pc-grille { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; align-items: start; }
    @media (max-width: 1050px) { .pc-grille { grid-template-columns: 1fr; } }
    .pc-grille .lignes + .lignes { margin-top: 0; }
    .pc-grille .large { grid-column: 1 / -1; }
    .pc-barre { width: 120px; height: 6px; border-radius: 3px; background: var(--surface); border: 1px solid var(--ligne); overflow: hidden; flex: none; }
    .pc-barre > span { display: block; height: 100%; background: var(--doux); }
    .pc-barre.ambre > span { background: var(--ambre-texte); }
    .pc-barre.rouge > span { background: var(--rouge-texte); }
    .pc-nombre { font-variant-numeric: tabular-nums; }
    .pc-message { white-space: normal; }
    .pc-alerte { border: 1px solid var(--ligne); border-left: 3px solid var(--rouge-texte); background: var(--carte); border-radius: var(--rayon); padding: 10px 14px; margin: 0 0 14px; font-size: 13px; color: var(--encre); display: flex; gap: 10px; align-items: center; }
    .pc-alerte.ambre { border-left-color: var(--ambre-texte); }
    .pc-alerte .espace { flex: 1; }
    .pc-outils { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin: 0 0 12px; }
    .pc-outils .champ-recherche { width: 240px; }
    .pc-coche { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; color: var(--doux); cursor: pointer; user-select: none; }
    .pc-coche input { margin: 0; width: 14px; height: 14px; accent-color: var(--violet); }
    .ligne.pc-eteint .ligne-titre { color: var(--gris); }
    #pc-comptes .ligne-actions { min-width: 100px; justify-content: flex-end; }
    .pc-cote-btn { display: flex; gap: 6px; }
    .pc-journal { font-family: var(--mono); font-size: 12px; background: var(--code); color: var(--code-texte); border-radius: 8px; padding: 10px 12px; max-height: 52vh; overflow: auto; white-space: pre-wrap; overflow-wrap: anywhere; margin: 10px 0 0; }
    .pc-aide { color: var(--gris); font-size: 12px; margin: 4px 0 0; line-height: 1.45; font-weight: 400; }
    .pc-sites { display: flex; flex-wrap: wrap; gap: 6px; padding: 12px 14px; }
    .pc-site { display: inline-flex; align-items: center; gap: 4px; font-size: 13px; border: 1px solid var(--ligne); border-radius: 6px; padding: 2px 4px 2px 8px; background: var(--carte); color: var(--encre); }
    .pc-site.nouveau { border-color: var(--violet); background: var(--violet-clair); }
    .pc-site button { border: 0; background: none; color: var(--gris); cursor: pointer; padding: 0 2px; display: inline-grid; place-items: center; }
    .pc-site button:hover { color: var(--rouge-texte); }
    .pc-ajout { display: flex; gap: 8px; padding: 0 14px 12px; }
    .pc-ajout input { flex: 1; }
    .pc-info { display: grid; grid-template-columns: 140px minmax(0, 1fr); gap: 6px 12px; font-size: 13px; padding: 12px 14px; }
    .pc-info .lib { color: var(--gris); }
    .pc-info .val { color: var(--encre); overflow-wrap: anywhere; display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
    .pc-reglages { width: min(760px, 94vw); }
    .pc-reglages h4 { margin: 18px 0 10px; font-size: 12px; font-weight: 600; color: var(--gris); text-transform: uppercase; letter-spacing: .04em; }
    .pc-reglages h4:first-of-type { margin-top: 6px; }
    .pc-deux { display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; }
    .pc-trois { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0 14px; }
    .pc-rangee { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) 30px; gap: 8px; margin-bottom: 8px; align-items: center; }
    .pc-rangees-vide { color: var(--gris); font-size: 12.5px; margin: 0 0 8px; }
    .pc-liens { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin: 0 0 14px; }
    .pc-defile { max-height: 68vh; overflow: auto; padding-right: 4px; }
    .pc-mdp { display: flex; gap: 8px; }
    .pc-mdp input { flex: 1; font-family: var(--mono); }
  `;
  document.head.append(style);

  const racine = () => $("#vue-parc");
  // Données du serveur (noms, chemins, messages) : jamais traduites.
  const brut = s => document.createTextNode(s ?? "");
  const stop = f => e => { e.stopPropagation(); f(e); };
  /** replaceChildren sans les vides (null, false) et avec les listes dépliées. */
  const remplir = (cible, ...enfants) => cible.replaceChildren(...enfants.flat(Infinity).filter(x => x !== null && x !== undefined && x !== false && x !== ""));

  // ------------------------------------------------------------ outils
  function dateLisible(texte) {
    const m = /^(\d{4})-(\d{2})-(\d{2})(?: (\d{2}:\d{2}))?/.exec(texte || "");
    if (!m) return texte || "";
    const date = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).toLocaleDateString(I18N.locale(), { day: "2-digit", month: "2-digit", year: "numeric" });
    return m[4] ? `${date} ${m[4]}` : date;
  }
  function quand(texte) {
    const m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})/.exec(texte || "");
    if (!m) return "";
    const minutes = Math.round((Date.now() - new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5])) / 60000);
    if (minutes < 2) return t("à l'instant");
    if (minutes < 60) return t("il y a {n} min", { n: minutes });
    if (minutes < 24 * 60) return t("il y a {n} h", { n: Math.floor(minutes / 60) });
    return t("le {date}", { date: dateLisible(texte) });
  }
  function joursDepuis(texte) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(texte || "");
    return m ? Math.floor((Date.now() - new Date(+m[1], +m[2] - 1, +m[3])) / 86400000) : null;
  }
  function taille(octets) {
    const unites = I18N.locale().startsWith("fr") ? ["o", "Ko", "Mo", "Go", "To"] : ["B", "KB", "MB", "GB", "TB"];
    let v = Number(octets) || 0, i = 0;
    while (v >= 1024 && i < unites.length - 1) { v /= 1024; i++; }
    return v.toLocaleString(I18N.locale(), { maximumFractionDigits: v < 10 && i >= 3 ? 1 : 0 }) + " " + unites[i];
  }
  function duree(secondes) {
    const s = Number(secondes) || 0, j = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60);
    return j ? t("{n} j", { n: j }) : t("{n} h {m} min", { n: h, m });
  }
  /** « OU=RH,OU=Users,DC=x » → « RH » ; « CN=Computers,DC=x » → « Computers ». */
  function nomConteneur(dn) {
    const m = /^(?:OU|CN)=((?:[^,\\]|\\.)*)/i.exec(dn || "");
    return m ? m[1].replace(/\\(.)/g, "$1") : dn || "";
  }
  async function appeler(chemin, donnees = {}) {
    try { return await api("/api/parc/" + chemin, donnees); }
    catch (e) { toast(e.message, "erreur", 6000); return null; }
  }
  const attente = texte => el("div", { class: "vide" }, icone("loader-circle"), texte);

  // ------------------------------------------------------------ page
  async function afficher() {
    const r = await appeler("etat");
    if (!r) return;
    P.etat = r;
    dessiner();
  }

  function dessiner() {
    const vue = racine();
    if (!vue || !P.etat) return;
    if (!P.etat.configure) { premierEcran(); return; }
    const onglets = [["tableau", "layout-grid", "Tableau de bord"], ["comptes", "users", "Comptes et postes"],
      ["actions", "play", "Actions"], ["sites", "shield", "Sites bloqués"]];
    remplir(vue, 
      el("div", { class: "barre-vue" },
        el("h2", {}, icone("server"), "Parc Windows"),
        el("div", { class: "espace" }),
        el("span", { class: "pc-etat", id: "pc-etat" }),
        el("button", { class: "btn", onclick: actualiser, disabled: P.releve ? "" : null }, icone("refresh-cw"), "Actualiser"),
        el("button", { class: "btn", onclick: reglages }, icone("settings"), "Réglages")),
      el("div", { class: "pc-onglets" },
        el("div", { class: "puces" }, onglets.map(([v, ic, titre]) =>
          el("button", { class: "puce" + (P.vue === v ? " actif" : ""), onclick: () => { P.vue = v; dessiner(); } }, icone(ic), titre)))),
      el("div", { id: "pc-zone" }));
    majEtat();
    ({ tableau: dessinerTableau, comptes: dessinerComptes, actions: dessinerActions, sites: dessinerSites })[P.vue]();
  }

  function majEtat() {
    const zone = $("#pc-etat");
    if (!zone) return;
    if (P.releve) { remplir(zone, icone("loader-circle"), t("Relevé en cours…")); return; }
    const date = P.etat.etat?.date;
    remplir(zone, date ? t("Relevé {quand}", { quand: quand(date) }) : t("Jamais relevé"));
  }

  function premierEcran() {
    remplir(racine(), 
      el("div", { class: "barre-vue" }, el("h2", {}, icone("server"), "Parc Windows")),
      el("div", { class: "vide" }, icone("server"),
        el("div", { style: "font-weight:500;color:var(--encre)" }, "Suivez un serveur Windows depuis ce PC"),
        el("p", { style: "max-width:560px;margin:6px auto 14px" }, "Le serveur doit accepter SSH avec une clé (application « SSH »). Mes outils y lit l'état des disques, du RAID, des machines virtuelles et des tâches planifiées, et vous prévient par la bulle en cas de problème."),
        el("button", { class: "btn principal", onclick: reglages }, icone("settings"), "Choisir le serveur")));
  }

  async function actualiser() {
    if (P.releve) return;
    P.releve = true;
    dessiner();
    const r = await appeler("actualiser");
    P.releve = false;
    if (r) P.etat = r;
    else { const e = await appeler("etat"); if (e) P.etat = e; }
    if (P.vue === "comptes") P.comptes = null;
    if (P.vue === "actions") P.services = null;
    if (P.vue === "sites" && !P.brouillon) P.sites = null;
    dessiner();
  }

  // ------------------------------------------------------- tableau de bord
  function dessinerTableau() {
    const zone = $("#pc-zone");
    const e = P.etat.etat;
    const echec = P.etat.echecs ? el("div", { class: "pc-alerte" }, icone("circle-alert"),
      el("span", { class: "sans-icone" }, t("Dernier essai échoué : {erreur}", { erreur: I18N.traduire(P.etat.derniere_erreur) }))) : null;
    if (!e) {
      remplir(zone, echec || "", P.releve ? attente("Relevé en cours…") : el("div", { class: "vide" }, icone("server"), "Cliquez sur « Actualiser » pour relever l'état du serveur."));
      return;
    }
    const problemes = P.etat.problemes || [];
    remplir(zone, 
      echec || "",
      el("div", { class: "pc-resume" },
        el("b", {}, brut(e.nom)), el("span", {}, brut(e.systeme)),
        e.demarre ? el("span", {}, t("Démarré le {date}", { date: dateLisible(e.demarre) })) : null,
        problemes.length ? el("span", { class: "etat-txt ambre" }, icone("triangle-alert"), t(problemes.length > 1 ? "{n} points à surveiller" : "{n} point à surveiller", { n: problemes.length }))
          : el("span", { class: "etat-txt vert" }, icone("circle-check"), "Tout va bien")),
      problemes.length ? el("div", { class: "lignes", style: "margin-bottom:14px" },
        el("div", { class: "titre-lignes" }, "Points à surveiller"),
        problemes.map(p => el("div", { class: "ligne" },
          el("span", { class: "ligne-ic", style: "color:var(--ambre-texte)" }, icone("triangle-alert")),
          el("div", { class: "ligne-corps" },
            el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(p.titre))),
            el("div", { class: "ligne-meta sans-icone" }, brut(p.detail)))))) : null,
      el("div", { class: "pc-grille" },
        blocDisques(e), blocRaid(e), blocVms(e), blocTaches(e)));
  }

  function blocDisques(e) {
    const seuil = P.etat.seuil_disque || 10;
    return el("div", { class: "lignes" },
      el("div", { class: "titre-lignes" }, "Disques"),
      (e.disques || []).map(d => {
        const pctLibre = d.taille ? (d.libre * 100) / d.taille : 100;
        const classe = pctLibre < seuil ? "rouge" : pctLibre < seuil * 2 ? "ambre" : "";
        return el("div", { class: "ligne" },
          el("span", { class: "ligne-ic" }, icone("hard-drive")),
          el("div", { class: "ligne-corps" },
            el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(d.lettre + ":" + (d.nom ? "  " + d.nom : "")))),
            el("div", { class: "ligne-meta pc-nombre" }, t("{libre} libres sur {taille}", { libre: taille(d.libre), taille: taille(d.taille) }))),
          el("div", { class: "ligne-cote" },
            el("span", { class: "pc-barre " + classe, title: Math.round(100 - pctLibre) + " %" }, el("span", { style: `width:${Math.max(0, Math.min(100, 100 - pctLibre)).toFixed(1)}%` })),
            el("span", { class: "pc-nombre", style: "min-width:38px;text-align:right" }, Math.round(100 - pctLibre) + " %")));
      }));
  }

  function blocRaid(e) {
    const ev = e.evenement;
    let contenu;
    if (!P.etat.source_evenements) contenu = el("div", { class: "ligne" }, el("div", { class: "ligne-corps ligne-meta pc-message" }, "Indiquez la source d'événements de votre contrôle du RAID dans les réglages."));
    else if (!ev || !ev.date) contenu = el("div", { class: "ligne" }, el("span", { class: "ligne-ic" }, icone("circle-help")), el("div", { class: "ligne-corps ligne-meta" }, "Aucun contrôle trouvé dans le journal."));
    else {
      const [lib, coul, ic] = ev.niveau && ev.niveau <= 2 ? ["Problème", "rouge", "circle-x"] : ev.niveau === 3 ? ["Avertissement", "ambre", "triangle-alert"] : ["OK", "vert", "circle-check"];
      contenu = el("div", { class: "ligne" },
        el("span", { class: "ligne-ic" }, icone("shield-check")),
        el("div", { class: "ligne-corps" },
          el("div", { class: "ligne-titre" }, el("span", {}, brut(dateLisible(ev.date)))),
          el("div", { class: "ligne-meta pc-message sans-icone" }, brut(ev.message))),
        el("div", { class: "ligne-cote" }, el("span", { class: "etat-txt " + coul }, icone(ic), lib)));
    }
    return el("div", { class: "lignes" }, el("div", { class: "titre-lignes" }, "Contrôle du RAID"), contenu);
  }

  const ETATS_VM = { Running: ["En marche", "vert"], Off: ["Arrêtée", "rouge"], Paused: ["En pause", "ambre"], Saved: ["Enregistrée", "ambre"] };
  function blocVms(e) {
    const vms = e.vms || [];
    return el("div", { class: "lignes" },
      el("div", { class: "titre-lignes" }, "Machines virtuelles"),
      !e.hyperv ? el("div", { class: "ligne" }, el("div", { class: "ligne-corps ligne-meta" }, "Hyper-V n'est pas installé sur ce serveur."))
        : !vms.length ? el("div", { class: "ligne" }, el("div", { class: "ligne-corps ligne-meta" }, "Aucune machine virtuelle."))
          : vms.map(v => {
            const [lib, coul] = ETATS_VM[v.etat] || [v.etat, "gris"];
            const meta = v.etat === "Running" ? [t("depuis {duree}", { duree: duree(v.duree) }), t("{memoire} de mémoire", { memoire: taille(v.memoire) })].join(" · ") : "";
            return el("div", { class: "ligne" },
              el("span", { class: "ligne-ic" }, icone("monitor")),
              el("div", { class: "ligne-corps" },
                el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(v.nom))),
                meta ? el("div", { class: "ligne-meta" }, meta) : null),
              el("div", { class: "ligne-cote" }, el("span", { class: "etat-txt " + coul }, lib)));
          }));
  }

  function resultatTache(x) {
    if (!x.trouvee) return ["Tâche introuvable", "rouge"];
    if (x.resultat === 0x41301 || x.etat === "Running") return ["En cours", "gris"];
    if (x.resultat === 0x41303 || !x.derniere) return ["Jamais lancée", "gris"];
    if (x.resultat === 0) return ["Réussie", "vert"];
    if ([0x41302, 0x41305, 0x41325].includes(x.resultat)) return ["En cours", "gris"];
    return ["Échec", "rouge", t("Code {code}", { code: "0x" + (x.resultat >>> 0).toString(16).toUpperCase() })];
  }
  function ligneTache(x, avecActions) {
    const [lib, coul, code] = resultatTache(x);
    const meta = [x.derniere ? t("Dernier passage le {date}", { date: dateLisible(x.derniere) }) : "",
      x.prochaine ? t("Prochain le {date}", { date: dateLisible(x.prochaine) }) : ""].filter(Boolean).join(" · ");
    const reglage = (P.etat.taches || []).find(r => r.nom.toLowerCase() === x.nom.toLowerCase());
    return el("div", { class: "ligne" },
      el("span", { class: "ligne-ic" }, icone("clock")),
      el("div", { class: "ligne-corps" },
        el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(x.nom))),
        meta ? el("div", { class: "ligne-meta" }, meta) : null),
      el("div", { class: "ligne-cote" },
        el("span", { class: "etat-txt " + coul, title: code || null }, lib),
        avecActions ? el("div", { class: "pc-cote-btn" },
          reglage?.journal ? el("button", { class: "btn petit", onclick: () => journal(x.nom) }, icone("scroll-text"), "Journal") : null,
          x.trouvee ? el("button", { class: "btn petit", onclick: () => lancerTache(x.nom) }, icone("play"), "Lancer") : null) : null));
  }
  function blocTaches(e, avecActions = false) {
    const taches = e.taches || [];
    return el("div", { class: "lignes" + (avecActions ? "" : "") },
      el("div", { class: "titre-lignes" }, "Tâches suivies"),
      taches.length ? taches.map(x => ligneTache(x, avecActions))
        : el("div", { class: "ligne" }, el("div", { class: "ligne-corps ligne-meta" }, "Aucune tâche suivie : ajoutez-en dans les réglages.")));
  }

  // ------------------------------------------------------- comptes et postes
  async function dessinerComptes() {
    const zone = $("#pc-zone");
    if (!P.comptes) {
      remplir(zone, attente("Chargement…"));
      const r = await appeler("comptes");
      if (!r) { remplir(zone, el("div", { class: "vide" }, icone("circle-alert"), "Le serveur ne répond pas : relevé impossible.")); return; }
      P.comptes = r;
      if (P.vue !== "comptes") return;
    }
    const c = P.comptes;
    const recherche = el("input", { class: "champ-recherche", type: "search", placeholder: "Rechercher…", value: P.recherche,
      oninput: e => { P.recherche = e.target.value; listeComptes(); } });
    remplir(zone, 
      el("div", { class: "pc-outils" },
        el("div", { class: "puces" },
          el("button", { class: "puce" + (P.liste === "utilisateurs" ? " actif" : ""), onclick: () => { P.liste = "utilisateurs"; dessinerComptes(); } },
            icone("user"), "Utilisateurs", el("span", { class: "compte" }, String(c.utilisateurs.length))),
          el("button", { class: "puce" + (P.liste === "postes" ? " actif" : ""), onclick: () => { P.liste = "postes"; dessinerComptes(); } },
            icone("monitor"), "Postes", el("span", { class: "compte" }, String(c.postes.length)))),
        recherche,
        el("label", { class: "pc-coche" }, el("input", { type: "checkbox", checked: P.desactives ? "" : null,
          onchange: e => { P.desactives = e.target.checked; listeComptes(); } }), el("span", {}, "Comptes désactivés")),
        el("div", { style: "flex:1" }),
        el("span", { class: "pc-etat" }, brut(c.domaine)),
        el("button", { class: "btn", onclick: () => { P.comptes = null; dessinerComptes(); } }, icone("refresh-cw"), "Actualiser"),
        P.liste === "utilisateurs" ? el("button", { class: "btn principal", onclick: nouveauCompte }, icone("user-plus"), "Nouveau compte") : null),
      el("div", { id: "pc-comptes" }));
    listeComptes();
  }

  function listeComptes() {
    const zone = $("#pc-comptes");
    if (!zone || !P.comptes) return;
    const mots = sansAccents(P.recherche).split(/\s+/).filter(Boolean);
    const liste = (P.liste === "postes" ? P.comptes.postes : P.comptes.utilisateurs).filter(x => {
      if (!P.desactives && !x.actif) return false;
      const tout = sansAccents([x.nom, x.sam, x.description, nomConteneur(x.conteneur), x.systeme, x.ip].join(" "));
      return mots.every(m => tout.includes(m));
    });
    remplir(zone, liste.length ? el("div", { class: "lignes" }, liste.map(P.liste === "postes" ? lignePoste : ligneUtilisateur))
      : el("div", { class: "vide" }, icone("search"), "Aucun compte trouvé."));
  }

  function connexion(x) {
    if (!x.derniere) return { texte: t("Jamais connecté"), inactif: false };
    const j = joursDepuis(x.derniere);
    return { texte: j > 90 ? t("Inactif depuis {n} jours", { n: j }) : t("Connexion le {date}", { date: dateLisible(x.derniere) }), inactif: j > 90 };
  }
  function etatCompte(x) {
    if (!x.actif) return el("span", { class: "etat-txt gris" }, "Désactivé");
    if (x.bloque) return el("span", { class: "etat-txt ambre" }, icone("lock"), "Bloqué");
    return el("span", { class: "etat-txt vert" }, "Activé");
  }

  function ligneUtilisateur(x) {
    const cx = connexion(x);
    const meta = [nomConteneur(x.conteneur), x.description].filter(Boolean).join(" · ");
    return el("div", { class: "ligne" + (x.actif ? "" : " pc-eteint") },
      el("span", { class: "ligne-ic" }, icone("user")),
      el("div", { class: "ligne-corps" },
        el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(x.nom)), el("span", { class: "tag sans-icone" }, brut(x.sam)),
          x.protege ? el("span", { class: "tag", title: "Compte protégé" }, icone("lock")) : null),
        el("div", { class: "ligne-meta sans-icone" }, brut(meta))),
      el("div", { class: "ligne-cote" },
        el("span", { class: cx.inactif ? "etat-txt ambre" : "" }, cx.texte),
        etatCompte(x)),
      x.protege ? el("div", { class: "ligne-actions" }) : el("div", { class: "ligne-actions" },
        x.bloque ? el("button", { class: "icone-btn", title: "Déverrouiller", onclick: stop(() => deverrouiller(x)) }, icone("lock-open")) : null,
        el("button", { class: "icone-btn", title: "Nouveau mot de passe", onclick: stop(() => motDePasse(x)) }, icone("key-round")),
        el("button", { class: "icone-btn", title: x.actif ? "Désactiver le compte" : "Activer le compte", onclick: stop(() => basculer(x, "utilisateur")) },
          icone(x.actif ? "circle-x" : "circle-check"))));
  }

  function lignePoste(x) {
    const cx = connexion(x);
    const meta = [x.systeme, x.ip, nomConteneur(x.conteneur), x.description].filter(Boolean).join(" · ");
    return el("div", { class: "ligne" + (x.actif ? "" : " pc-eteint") },
      el("span", { class: "ligne-ic" }, icone(x.protege ? "server" : "monitor")),
      el("div", { class: "ligne-corps" },
        el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(x.nom))),
        el("div", { class: "ligne-meta sans-icone" }, brut(meta))),
      el("div", { class: "ligne-cote" },
        el("span", { class: cx.inactif ? "etat-txt ambre" : "" }, cx.texte),
        etatCompte(x)),
      x.protege ? el("div", { class: "ligne-actions" }) : el("div", { class: "ligne-actions" },
        el("button", { class: "icone-btn", title: x.actif ? "Désactiver le compte" : "Activer le compte", onclick: stop(() => basculer(x, "poste")) },
          icone(x.actif ? "circle-x" : "circle-check"))));
  }

  async function basculer(x, type) {
    if (x.actif) {
      const texte = type === "poste" ? "Le poste ne pourra plus ouvrir de session sur le domaine. Il peut être réactivé à tout moment."
        : "La personne ne pourra plus se connecter. La date est ajoutée à la description ; le compte peut être réactivé à tout moment.";
      if (!(await confirmer(icone("circle-x"), t("Désactiver « {nom} » ?", { nom: x.nom }), texte, "Désactiver le compte"))) return;
    }
    const r = await appeler("compte/activer", { type, sam: x.sam, actif: !x.actif });
    if (!r) return;
    x.actif = !x.actif;
    x.description = r.description ?? x.description;
    toast(x.actif ? "Compte activé" : "Compte désactivé", "succes");
    listeComptes();
  }

  async function deverrouiller(x) {
    if (!(await appeler("compte/deverrouiller", { sam: x.sam }))) return;
    x.bloque = false;
    toast("Compte déverrouillé", "succes");
    listeComptes();
  }

  /** Un mot de passe de 14 caractères, lisible (sans 0/O ni 1/l/I). */
  function genererMotDePasse() {
    const groupes = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnopqrstuvwxyz", "23456789", "!#%+-=?@"];
    const tous = groupes.join("");
    const hasard = n => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; };
    const c = groupes.map(g => g[hasard(g.length)]);
    while (c.length < 14) c.push(tous[hasard(tous.length)]);
    for (let i = c.length - 1; i > 0; i--) { const j = hasard(i + 1); [c[i], c[j]] = [c[j], c[i]]; }
    return c.join("");
  }
  function champMotDePasse() {
    const entree = el("input", { type: "text", autocomplete: "off", spellcheck: "false", value: genererMotDePasse() });
    const bloc = el("div", { class: "pc-mdp" }, entree,
      el("button", { class: "btn", type: "button", onclick: () => { entree.value = genererMotDePasse(); } }, icone("refresh-cw"), "Générer"),
      el("button", { class: "btn", type: "button", onclick: () => copier(entree.value, t("Mot de passe copié")) }, icone("copy"), "Copier"));
    return { entree, bloc };
  }

  function motDePasse(x) {
    const { entree, bloc } = champMotDePasse();
    const changer = el("input", { type: "checkbox", checked: "" });
    const valider = async bouton => {
      bouton.disabled = true;
      const r = await appeler("compte/mot_de_passe", { sam: x.sam, mot_de_passe: entree.value, changer: changer.checked });
      bouton.disabled = false;
      if (!r) return;
      entree.value = "";
      fermer();
      x.bloque = false;
      toast("Mot de passe changé", "succes");
      listeComptes();
    };
    fenetre([
      el("h3", {}, t("Nouveau mot de passe pour « {nom} »", { nom: x.nom })),
      el("p", { class: "pc-aide" }, "Le mot de passe part au serveur pour cette seule action : il n'est enregistré nulle part."),
      el("label", { class: "champ", style: "margin-top:12px" }, "Mot de passe", bloc),
      el("label", { class: "pc-coche" }, changer, el("span", {}, "À changer à la prochaine connexion")),
      el("div", { class: "actions" },
        el("button", { class: "btn", onclick: () => { entree.value = ""; fermer(); } }, "Annuler"),
        el("button", { class: "btn principal", onclick: e => valider(e.currentTarget) }, icone("key-round"), "Changer le mot de passe"))]);
    $("#fenetre").style.width = "min(560px, 94vw)";
  }

  function nouveauCompte() {
    const ous = P.comptes?.ous || [];
    const prenom = el("input", { type: "text", autocomplete: "off" });
    const nom = el("input", { type: "text", autocomplete: "off" });
    const sam = el("input", { type: "text", autocomplete: "off", maxlength: "20" });
    const description = el("input", { type: "text", autocomplete: "off", maxlength: "200" });
    const ou = el("select", {}, ous.map(o => el("option", { value: o.dn }, brut(o.dn.replace(/,DC=.*$/i, "")))));
    const { entree, bloc } = champMotDePasse();
    const changer = el("input", { type: "checkbox", checked: "" });
    let samTouche = false;
    sam.addEventListener("input", () => { samTouche = true; });
    const proposer = () => {
      if (samTouche) return;
      const p = sansAccents(prenom.value).replace(/[^a-z0-9]/g, ""), n = sansAccents(nom.value).replace(/[^a-z0-9]/g, "");
      sam.value = (p ? p + (n ? "." + n[0] : "") : n).slice(0, 20);
    };
    prenom.addEventListener("input", proposer);
    nom.addEventListener("input", proposer);
    const valider = async bouton => {
      bouton.disabled = true;
      const r = await appeler("compte/creer", { prenom: prenom.value, nom: nom.value, sam: sam.value, ou: ou.value,
        description: description.value, mot_de_passe: entree.value, changer: changer.checked });
      bouton.disabled = false;
      if (!r) return;
      entree.value = "";
      fermer();
      toast("Compte créé", "succes");
      P.comptes = null;
      dessinerComptes();
    };
    fenetre([
      el("h3", {}, "Nouveau compte"),
      el("p", { class: "pc-aide" }, "Le compte est actif tout de suite. Les stratégies de son emplacement s'appliquent à sa première connexion."),
      el("div", { class: "pc-deux", style: "margin-top:12px" },
        el("label", { class: "champ" }, "Prénom", prenom),
        el("label", { class: "champ" }, "Nom de famille", nom),
        el("label", { class: "champ" }, "Identifiant de connexion", sam),
        el("label", { class: "champ" }, "Description", description)),
      el("label", { class: "champ" }, "Emplacement (unité d'organisation)", ou),
      el("label", { class: "champ" }, "Mot de passe", bloc),
      el("label", { class: "pc-coche" }, changer, el("span", {}, "À changer à la prochaine connexion")),
      el("div", { class: "actions" },
        el("button", { class: "btn", onclick: () => { entree.value = ""; fermer(); } }, "Annuler"),
        el("button", { class: "btn principal", onclick: e => valider(e.currentTarget) }, icone("user-plus"), "Créer le compte"))]);
    $("#fenetre").style.width = "min(640px, 94vw)";
    prenom.focus();
  }

  // ------------------------------------------------------------ actions
  async function dessinerActions() {
    const zone = $("#pc-zone");
    const e = P.etat.etat || { taches: [] };
    const redemarrage = P.redemarrage && P.redemarrage > Date.now()
      ? el("div", { class: "pc-alerte ambre" }, icone("triangle-alert"),
        el("span", {}, "Le serveur redémarre dans deux minutes. Vous pouvez encore annuler."),
        el("div", { class: "espace" }),
        el("button", { class: "btn petit", onclick: annulerRedemarrage }, icone("octagon-x"), "Annuler le redémarrage")) : null;
    remplir(zone, 
      redemarrage || "",
      el("div", { class: "pc-grille" },
        el("div", { class: "large" }, blocTaches(e, true)),
        el("div", { class: "lignes large", id: "pc-services" }, el("div", { class: "titre-lignes" }, "Services"), attente("Chargement…")),
        el("div", { class: "lignes large" },
          el("div", { class: "titre-lignes" }, "Serveur"),
          el("div", { class: "ligne" },
            el("span", { class: "ligne-ic" }, icone("refresh-cw")),
            el("div", { class: "ligne-corps" },
              el("div", { class: "ligne-titre" }, el("span", {}, "Redémarrer le serveur")),
              el("div", { class: "ligne-meta" }, "Toutes les machines virtuelles et les connexions sont coupées pendant le redémarrage.")),
            el("div", { class: "ligne-cote" }, el("button", { class: "btn petit", onclick: redemarrerServeur }, icone("refresh-cw"), "Redémarrer"))))));
    if (!(P.etat.services || []).length) { dessinerServices([]); return; }
    if (!P.services) {
      const r = await appeler("services");
      P.services = r ? r.services : [];
    }
    if (P.vue === "actions") dessinerServices(P.services);
  }

  const ETATS_SERVICE = { Running: ["En marche", "vert"], Stopped: ["Arrêté", "rouge"], Absent: ["Absent", "rouge"], Erreur: ["Erreur", "rouge"] };
  function dessinerServices(liste) {
    const zone = $("#pc-services");
    if (!zone) return;
    remplir(zone, el("div", { class: "titre-lignes" }, "Services"),
      ...(liste.length ? liste.map(s => {
        const [lib, coul] = ETATS_SERVICE[s.etat] || [s.etat, "gris"];
        const ou = s.vm ? t("Machine virtuelle {nom}", { nom: s.vm }) : t("Serveur");
        return el("div", { class: "ligne" },
          el("span", { class: "ligne-ic" }, icone("cog")),
          el("div", { class: "ligne-corps" },
            el("div", { class: "ligne-titre" }, el("span", { class: "sans-icone" }, brut(s.affiche || s.nom)), el("span", { class: "tag sans-icone" }, brut(s.nom))),
            el("div", { class: "ligne-meta sans-icone" }, brut(s.erreur ? I18N.traduire(s.erreur) : ou))),
          el("div", { class: "ligne-cote" },
            el("span", { class: "etat-txt " + coul }, lib),
            s.etat !== "Absent" && s.etat !== "Erreur" ? el("button", { class: "btn petit", onclick: () => redemarrerService(s) }, icone("refresh-cw"), "Redémarrer") : null));
      }) : [el("div", { class: "ligne" }, el("div", { class: "ligne-corps ligne-meta" }, "Aucun service choisi : ajoutez-en dans les réglages."))]));
  }

  async function lancerTache(nom) {
    if (!(await confirmer(icone("play"), t("Lancer « {nom} » maintenant ?", { nom }), "La tâche démarre tout de suite sur le serveur, comme à son heure habituelle.", "Lancer"))) return;
    if (!(await appeler("tache/lancer", { nom }))) return;
    toast("Tâche lancée", "succes");
    setTimeout(async () => { const r = await appeler("actualiser"); if (r) { P.etat = r; if (P.vue === "actions" || P.vue === "tableau") dessiner(); } }, 4000);
  }

  async function journal(nom) {
    fenetre([el("h3", {}, t("Journal de « {nom} »", { nom })), attente("Chargement…")]);
    $("#fenetre").style.width = "min(860px, 94vw)";
    const r = await appeler("tache/journal", { nom });
    if (!r) { fermer(); return; }
    fenetre([
      el("h3", {}, t("Journal de « {nom} »", { nom })),
      r.fichier ? el("p", { class: "pc-aide sans-icone" }, brut(r.fichier), " · ", t("Modifié le {date}", { date: dateLisible(r.modifie) })) : null,
      r.lignes && r.lignes.length ? el("pre", { class: "pc-journal sans-icone" }, brut(r.lignes.join("\n")))
        : el("p", { class: "pc-aide" }, "Journal vide ou introuvable."),
      el("div", { class: "actions" }, el("button", { class: "btn principal", onclick: fermer }, "Fermer"))]);
    $("#fenetre").style.width = "min(860px, 94vw)";
    const pre = $("#fenetre .pc-journal");
    if (pre) pre.scrollTop = pre.scrollHeight;
  }

  async function redemarrerService(s) {
    if (!(await confirmer(icone("refresh-cw"), t("Redémarrer le service « {nom} » ?", { nom: s.affiche || s.nom }), "Le service s'arrête quelques secondes, puis repart.", "Redémarrer"))) return;
    const r = await appeler("service/redemarrer", { nom: s.nom, vm: s.vm });
    if (!r) return;
    s.etat = r.etat;
    toast("Service redémarré", "succes");
    dessinerServices(P.services);
  }

  function redemarrerServeur() {
    const nomServeur = P.etat.etat?.nom;
    if (!nomServeur) { toast("Actualisez d'abord le tableau de bord.", "erreur"); return; }
    const saisie = el("input", { type: "text", autocomplete: "off", spellcheck: "false" });
    const bouton = el("button", { class: "btn principal", disabled: "" }, icone("refresh-cw"), "Redémarrer le serveur");
    saisie.addEventListener("input", () => { bouton.disabled = saisie.value.trim().toUpperCase() !== nomServeur.toUpperCase(); });
    bouton.addEventListener("click", async () => {
      bouton.disabled = true;
      const r = await appeler("serveur/redemarrer", { nom: saisie.value });
      if (!r) { bouton.disabled = false; return; }
      fermer();
      P.redemarrage = Date.now() + (r.delai || 120) * 1000;
      setTimeout(() => { if (P.vue === "actions") dessiner(); }, (r.delai || 120) * 1000 + 500);
      dessiner();
    });
    fenetre([
      el("div", { class: "gros" }, icone("triangle-alert")),
      el("h3", {}, "Redémarrer le serveur"),
      el("p", {}, "Toutes les machines virtuelles et les connexions sont coupées pendant le redémarrage."),
      el("label", { class: "champ", style: "margin-top:10px;text-align:left" }, t("Pour confirmer, tapez le nom du serveur : {nom}", { nom: nomServeur }), saisie),
      el("div", { class: "actions" }, el("button", { class: "btn", onclick: fermer }, "Annuler"), bouton)], true);
    saisie.focus();
  }

  async function annulerRedemarrage() {
    const r = await appeler("serveur/annuler");
    if (!r) return;
    P.redemarrage = null;
    toast(r.annule ? "Redémarrage annulé" : "Aucun redémarrage à annuler.", r.annule ? "succes" : "");
    dessiner();
  }

  // ------------------------------------------------------------ sites bloqués
  async function dessinerSites() {
    const zone = $("#pc-zone");
    if (!P.etat.gpo) { remplir(zone, el("div", { class: "vide" }, icone("shield"), "Indiquez la stratégie de groupe des sites bloqués dans les réglages.")); return; }
    if (!P.sites) {
      remplir(zone, attente("Chargement…"));
      const r = await appeler("sites");
      if (!r) { remplir(zone, el("div", { class: "vide" }, icone("circle-alert"), "Le serveur ne répond pas : relevé impossible.")); return; }
      P.sites = r;
      P.brouillon = null;
      if (P.vue !== "sites") return;
    }
    const s = P.sites;
    const liste = P.brouillon || s.domaines;
    const origine = new Set(s.domaines);
    const actuels = new Set(liste);
    const changements = liste.filter(d => !origine.has(d)).length + s.domaines.filter(d => !actuels.has(d)).length;
    const entree = el("input", { type: "text", placeholder: "ex. youtube.com, netflix.com", onkeydown: e => { if (e.key === "Enter") ajouter(); } });
    const ajouter = () => {
      const morceaux = entree.value.split(/[\s,;]+/).map(nettoyer).filter(Boolean);
      if (!morceaux.length) return;
      const suite = [...liste];
      let deja = 0;
      for (const m of morceaux) { if (suite.includes(m)) deja++; else suite.push(m); }
      if (deja && deja === morceaux.length) { toast("Déjà dans la liste"); return; }
      P.brouillon = suite;
      dessinerSites();
      $("#pc-zone input[type=text]")?.focus();
    };
    const retirer = d => { P.brouillon = liste.filter(x => x !== d); dessinerSites(); };
    remplir(zone, 
      changements ? el("div", { class: "pc-alerte ambre" }, icone("pencil"),
        el("span", {}, t("{n} modification(s) à enregistrer", { n: changements })),
        el("div", { class: "espace" }),
        el("button", { class: "btn petit", onclick: () => { P.brouillon = null; dessinerSites(); } }, "Annuler"),
        el("button", { class: "btn petit principal", onclick: e => enregistrerSites(e.currentTarget) }, icone("check"), "Enregistrer")) : null,
      el("div", { class: "pc-grille" },
        el("div", { class: "lignes large" },
          el("div", { class: "titre-lignes" }, "Stratégie de groupe"),
          el("div", { class: "pc-info" },
            el("span", { class: "lib" }, "Stratégie de groupe"), el("span", { class: "val sans-icone" }, brut(s.gpo)),
            el("span", { class: "lib" }, "Appliquée à"),
            el("span", { class: "val" }, s.liens.length ? s.liens.map(l => el("span", { class: "tag sans-icone", title: l }, brut(nomConteneur(l))))
              : el("span", { class: "etat-txt ambre" }, "Aucune unité d'organisation : la stratégie ne s'applique nulle part.")),
            el("span", { class: "lib" }, "Sites bloqués"), el("span", { class: "val" }, t("{n} sites", { n: s.domaines.length }), s.modifiee ? " · " + t("Modifiée le {date}", { date: dateLisible(s.modifiee) }) : ""))),
        el("div", { class: "lignes large" },
          el("div", { class: "titre-lignes" }, t("Sites bloqués") + " · " + liste.length),
          liste.length ? el("div", { class: "pc-sites" }, liste.map(d => el("span", { class: "pc-site sans-icone" + (origine.has(d) ? "" : " nouveau") },
            brut(d), el("button", { title: "Retirer", onclick: () => retirer(d) }, icone("x")))))
            : el("div", { class: "pc-sites" }, el("span", { class: "pc-aide" }, "Aucun site bloqué.")),
          el("div", { class: "pc-ajout" }, entree, el("button", { class: "btn", onclick: ajouter }, icone("plus"), "Ajouter")),
          el("p", { class: "pc-aide", style: "padding:0 14px 12px;margin:0" }, "Bloque aussi les sous-domaines (www, m…) dans Chrome, Edge, Brave et Firefox."))));
  }

  /** Nettoyage rapide côté page ; le serveur local vérifie de nouveau. */
  function nettoyer(texte) {
    let t2 = String(texte || "").trim().toLowerCase().replace(/^[a-z][a-z0-9+.-]*:\/\//, "").split(/[/?#:]/)[0].replace(/^\.+|\.+$/g, "");
    if (t2.startsWith("*.")) t2 = t2.slice(2);
    if (t2.startsWith("www.")) t2 = t2.slice(4);
    return t2;
  }

  async function enregistrerSites(bouton) {
    bouton.disabled = true;
    const r = await appeler("sites/enregistrer", { domaines: P.brouillon || P.sites.domaines });
    bouton.disabled = false;
    if (!r) return;
    toast("Liste enregistrée : les postes l'appliquent à leur prochaine mise à jour des stratégies (90 minutes au plus).", "succes", 6000);
    P.sites = null;
    P.brouillon = null;
    dessinerSites();
  }

  // ------------------------------------------------------------ réglages
  async function reglages() {
    const r = await appeler("reglages");
    if (!r) return;
    const g = r.reglages;
    let disponibles = [];
    const vms = r.vms.length ? r.vms : [g.vm_annuaire, ...g.services.map(s => s.vm)].filter(Boolean).filter((v, i, a) => a.indexOf(v) === i);

    const serveur = el("input", { type: "text", list: "pc-ssh", value: g.serveur, autocomplete: "off", spellcheck: "false" });
    const listeSsh = el("datalist", { id: "pc-ssh" }, r.serveurs_ssh.map(s => el("option", { value: s.alias }, brut(s.nom))));
    const compte = el("input", { type: "text", value: g.vm_compte, placeholder: "ex. DOMAINE\\administrateur", autocomplete: "off", spellcheck: "false" });
    const mdp = el("input", { type: "password", autocomplete: "new-password", placeholder: r.mot_de_passe_enregistre ? "Enregistré : laisser vide pour le garder" : "" });
    const optionsVm = choisi => [el("option", { value: "" }, "Le serveur lui-même"),
      ...vms.map(v => el("option", { value: v, selected: v === choisi ? "" : null }, brut(v)))];
    const annuaire = el("select", {}, optionsVm(g.vm_annuaire));
    const gpo = el("input", { type: "text", value: g.gpo, autocomplete: "off" });
    const source = el("input", { type: "text", value: g.source_evenements, autocomplete: "off", spellcheck: "false" });
    const seuil = el("input", { type: "number", min: "1", max: "50", value: String(g.seuil_disque) });
    const intervalle = el("input", { type: "number", min: "0", max: "1440", step: "15", value: String(g.intervalle) });
    const resultat = el("span", { class: "pc-aide", style: "margin:0" });

    const listeTaches = el("datalist", { id: "pc-taches" });
    const taches = el("div", {});
    const ajouterTache = (t0 = { nom: "", journal: "" }) => {
      const rangee = el("div", { class: "pc-rangee" },
        el("input", { type: "text", list: "pc-taches", value: t0.nom, placeholder: "Nom de la tâche", "data-r": "nom" }),
        el("input", { type: "text", value: t0.journal, placeholder: "Dossier ou fichier du journal (facultatif)", "data-r": "journal", spellcheck: "false" }),
        el("button", { class: "icone-btn", type: "button", title: "Retirer", onclick: () => rangee.remove() }, icone("x")));
      taches.append(rangee);
    };
    g.taches.forEach(ajouterTache);
    const services = el("div", {});
    const ajouterService = (s0 = { nom: "", vm: "" }) => {
      const rangee = el("div", { class: "pc-rangee" },
        el("input", { type: "text", value: s0.nom, placeholder: "Nom du service", "data-r": "nom", spellcheck: "false" }),
        el("select", { "data-r": "vm" }, el("option", { value: "" }, "Serveur"),
          ...vms.map(v => el("option", { value: v, selected: v === s0.vm ? "" : null }, brut(t("Machine virtuelle {nom}", { nom: v }))))),
        el("button", { class: "icone-btn", type: "button", title: "Retirer", onclick: () => rangee.remove() }, icone("x")));
      services.append(rangee);
    };
    g.services.forEach(ajouterService);
    const rangees = (bloc, champs) => [...bloc.querySelectorAll(".pc-rangee")].map(x =>
      Object.fromEntries(champs.map(c => [c, x.querySelector(`[data-r=${c}]`).value.trim()]))).filter(x => x.nom);
    const valeurs = () => ({ serveur: serveur.value.trim(), vm_compte: compte.value.trim(), mot_de_passe: mdp.value,
      vm_annuaire: annuaire.value, gpo: gpo.value.trim(), source_evenements: source.value.trim(),
      seuil_disque: Number(seuil.value), intervalle: Number(intervalle.value),
      taches: rangees(taches, ["nom", "journal"]), services: rangees(services, ["nom", "vm"]) });

    const enregistrer = async (silencieux = false) => {
      const v = valeurs();
      const rep = await appeler("reglages/enregistrer", v);
      if (!rep) return false;
      mdp.value = "";
      if (rep.mot_de_passe_enregistre) mdp.placeholder = t("Enregistré : laisser vide pour le garder");
      if (!silencieux) toast("Réglages enregistrés", "succes");
      return true;
    };
    const tester = async bouton => {
      if (!(await enregistrer(true))) return;
      bouton.disabled = true;
      remplir(resultat, icone("loader-circle"), t("Connexion…"));
      const rep = await appeler("tester");
      bouton.disabled = false;
      if (!rep) { remplir(resultat); return; }
      remplir(resultat, 
        el("span", { class: "etat-txt vert" }, icone("circle-check"), t("Serveur joint : {nom}", { nom: rep.serveur })),
        rep.annuaire ? el("span", { class: "etat-txt vert", style: "margin-left:10px" }, icone("circle-check"), t("Annuaire joint : {nom}", { nom: rep.annuaire })) : null,
        rep.erreur_annuaire ? el("span", { class: "etat-txt rouge", style: "margin-left:10px" }, icone("circle-x"), I18N.traduire(rep.erreur_annuaire)) : null);
    };
    const lireTaches = async bouton => {
      if (!(await enregistrer(true))) return;
      bouton.disabled = true;
      const rep = await appeler("taches/disponibles");
      bouton.disabled = false;
      if (!rep) return;
      disponibles = rep.taches;
      listeTaches.replaceChildren(...disponibles.map(x => el("option", { value: x.nom }, brut(x.description || ""))));
      toast(t("{n} tâches trouvées", { n: disponibles.length }));
      if (!taches.querySelector(".pc-rangee")) ajouterTache();
    };

    const champ = (lib, entree, aide = null) => el("label", { class: "champ" }, lib, entree, aide ? el("small", { class: "pc-aide" }, aide) : null);
    fenetre([
      el("h3", {}, "Réglages du parc"),
      el("div", { class: "pc-defile" },
        el("h4", {}, "Connexion"),
        champ("Serveur SSH", serveur, "Un serveur de l'application « SSH », ou un nom d'hôte de votre fichier ~/.ssh/config."),
        listeSsh,
        el("div", { class: "pc-liens" }, el("button", { class: "btn petit", type: "button", onclick: e => tester(e.currentTarget) }, icone("plug"), "Tester la connexion"), resultat),
        el("h4", {}, "Machines virtuelles et annuaire"),
        el("div", { class: "pc-deux" },
          champ("Compte d'administration des VM", compte, "Sert à PowerShell Direct, dans les machines virtuelles (annuaire, services)."),
          champ("Mot de passe du compte", mdp, "Rangé dans le coffre de Windows, jamais dans un fichier."),
          champ("Annuaire (Active Directory)", annuaire),
          champ("Stratégie des sites bloqués", gpo, "Nom exact de la stratégie de groupe (partie Utilisateur).")),
        r.mot_de_passe_enregistre ? el("div", { class: "pc-liens" }, el("button", { class: "btn petit discret", type: "button", onclick: async () => {
          if (await appeler("reglages/oublier")) { mdp.placeholder = ""; toast("Mot de passe oublié"); }
        } }, icone("trash-2"), "Oublier le mot de passe")) : null,
        el("h4", {}, "Tâches suivies"),
        taches, listeTaches,
        el("div", { class: "pc-liens" },
          el("button", { class: "btn petit", type: "button", onclick: () => ajouterTache() }, icone("plus"), "Ajouter une tâche"),
          el("button", { class: "btn petit", type: "button", onclick: e => lireTaches(e.currentTarget) }, icone("list"), "Lire les tâches du serveur")),
        el("h4", {}, "Services"),
        services,
        el("div", { class: "pc-liens" }, el("button", { class: "btn petit", type: "button", onclick: () => ajouterService() }, icone("plus"), "Ajouter un service")),
        el("h4", {}, "Surveillance"),
        el("div", { class: "pc-trois" },
          champ("Source d'événements du contrôle du RAID", source, "Journal Application. Laisser vide si le serveur n'en a pas."),
          champ("Alerte disque sous (%)", seuil),
          champ("Relevé automatique (minutes, 0 : jamais)", intervalle))),
      el("div", { class: "actions" },
        el("button", { class: "btn", onclick: () => { mdp.value = ""; fermer(); } }, "Annuler"),
        el("button", { class: "btn principal", onclick: async () => {
          if (!(await enregistrer())) return;
          fermer();
          P.comptes = null; P.services = null; P.sites = null; P.brouillon = null;
          afficher();
        } }, icone("check"), "Enregistrer"))]);
    $("#fenetre").classList.add("pc-reglages");
    $("#fenetre").style.width = "min(760px, 94vw)";
  }

  // ------------------------------------------------------------ accueil
  async function carteAccueil() {
    let r;
    try { r = await api("/api/parc/etat", {}); } catch { return null; }
    if (!r.configure || !(r.problemes || []).length) return null;
    return el("div", { class: "carte-jour", onclick: () => montrerVue("parc") },
      el("h4", {}, icone("server"), "Parc Windows"),
      r.problemes.slice(0, 4).map(p => el("div", { class: "ligne-jour" },
        el("span", { class: "heure", style: "color:var(--ambre-texte)" }, icone("triangle-alert")),
        el("span", { class: "sans-icone", style: "flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" }, brut(p.titre)))));
  }

  VUES.parc = {
    afficher,
    titre: "Parc Windows", icone: icone("server"), groupe: "dev", ordre: 65,
    description: "Suivre un serveur Windows et son domaine : disques, RAID, machines virtuelles, sauvegardes, comptes, postes et sites bloqués.",
    profils: [],
    carteAccueil,
    commandes: () => [{ icone: icone("refresh-cw"), titre: t("Parc Windows") + " : " + t("Actualiser"), detail: "",
      action: () => { montrerVue("parc"); P.vue = "tableau"; actualiser(); } }],
  };
})();
