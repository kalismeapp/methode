# Méthode de travail avec Claude Code · la rigueur d'abord

*[English version](README.md)* · La méthode elle-même (principes, skills, code) est rédigée en anglais ; ce texte en donne la présentation en français.

Un assistant de code peut se tromper avec assurance. Il annonce « c'est fait » sur un fichier qu'il
n'a pas relu, rend un test vert qui ne pouvait pas échouer, ou tranche une question qui ne lui
appartenait pas. Ce dépôt réunit des règles, des skills et de petits garde-fous qui aident à attraper
ces erreurs, font de chacune un contrôle, et vous renvoient les vraies décisions.

Il est né de la construction et de l'exploitation de [Kalisme](https://kalisme.com), une
application iOS et Android, et il est partagé ici. Rien du
projet lui-même ne s'y trouve : seulement la manière de travailler, réécrite pour s'appliquer à
n'importe quel projet.

## Commencer ici : trois gestes

1. **Trouver lesquels de vos contrôles sont aveugles.** Copier `guards/gate_selftest.py`, décrire
   vos contrôles existants dans `tools/gates.json` (format : l'exemple à deux contrôles de
   [`kalismeapp/gate-selftest`](https://github.com/kalismeapp/gate-selftest/blob/main/gates.example.json) ;
   `guards/gates.example.json` décrit les contrôles de l'installation complète, plus bas), puis lancer
   `python3 gate_selftest.py tools/gates.json`. Chaque contrôle tourne sur une copie propre, puis
   sur une copie où l'on a injecté le défaut qu'il prétend attraper. Un contrôle qui reste vert est
   aveugle. Le script existe aussi seul, dans ce dépôt.
2. **Coller une règle dans votre `CLAUDE.md` :** « Écrit, commité, poussé et en ligne sont quatre
   états différents. Avant d'en annoncer un, le prouver par une commande (`grep`, `git log`,
   `git status`, la page servie). »
3. **Si plusieurs sessions partagent un même dossier de travail**, brancher
   [`guards/collision_probe.py`](guards/collision_probe.py) en hook `PreToolUse`, et commiter par
   `git commit -- <chemins>`, jamais `git add -A`.

Tout le reste est facultatif et peut venir plus tard.

## Ce que ça attrape

Un projet a deux contrôles : l'un pour les affichages de débogage oubliés, l'autre pour les
marqueurs TODO oubliés. Les deux sont verts. La contre-épreuve injecte le défaut que chacun
prétend attraper :

```
$ python3 guards/gate_selftest.py tools/gates.json
[healthy] no_print: red on the injected defect
[blind] no_todo: green despite the injected defect
```

Le second contrôle était `! grep -rn "TODO" src/ | grep -v "src/"` : le filtre retire chaque ligne
trouvée, il ne pouvait donc jamais échouer. Il était vert depuis le premier jour, et personne ne
l'aurait regardé.

Chaque contrôle se décrit une fois, avec le défaut qui doit le faire passer au rouge (ajouté en
fin de fichier avant de rejouer le contrôle sur une copie). Voici le contrôle aveugle ci-dessus,
tel que la contre-épreuve l'a lu ; la commande corrigée est `! grep -rn TODO src/` :

```json
{ "name": "no_todo",
  "command": ["sh", "-c", "! grep -rn TODO src/ | grep -v src/"],
  "covers": "TODO markers left in src/",
  "does_not_cover": "markers spelled differently (FIXME, XXX)",
  "counter_test": { "file": "src/app.py", "injection": "\n# TODO remove\n" } }
```

## Les sept mécanismes

1. **Vérifier avant d'affirmer.** Toute affirmation se prouve par une commande, y compris le
   compte rendu de l'assistant lui-même.
2. **Des contrôles qui ont fait la preuve qu'ils savent échouer.** Un contrôle n'est accepté
   qu'après sa contre-épreuve : on injecte le défaut, il doit passer au rouge. Chaque contrôle
   déclare ce qu'il ne couvre pas.
3. **Chaque correction devient une leçon, chaque leçon qui revient devient un contrôle.** Les
   leçons sont datées, rangées par thème, et lues par domaine plutôt qu'en entier.
4. **Un registre de décisions.** Ce que l'assistant peut mesurer ou faire est du travail. Seuls
   l'irréversible et l'externe vous reviennent, par écrit, avec une sonde, une recommandation, et
   un défaut daté quand la décision est réversible.
5. **Une restitution de forme constante.** À l'objectif atteint, toujours trois sections : ce
   qui est fait et où c'est arrivé, ce qu'il reste et qui le tient, ce que vous devez trancher.
6. **Capitaliser.** À l'objectif atteint, une méthode réutilisable est-elle née, et doit-elle
   devenir une skill ?
7. **Plusieurs sessions, un seul dépôt.** Un registre des fichiers réservés qui refuse la
   modification d'un fichier tenu par une autre session (modifications faites par les outils
   d'édition de Claude Code), des commits ciblés, une file de push
   pour que les sessions d'une même branche poussent chacune à son tour, et aucune action sur ce
   qu'une autre session tient.

Les fichiers destinés à l'assistant parlent à la première personne (« I ») et vous désignent
comme « the user ». Le détail, et le pourquoi de chaque règle :
[`method/PRINCIPLES.md`](method/PRINCIPLES.md).

## Ce que contient le dépôt

| Dossier | Contenu |
|---|---|
| [`method/`](method/) | Les principes, classés par mécanisme |
| [`template/CLAUDE.md`](template/CLAUDE.md) | Un `CLAUDE.md` de départ, avec les règles de base rendues génériques |
| [`skills/`](skills/) | Les skills de la méthode, prêtes à copier dans `.claude/skills/` |
| [`guards/`](guards/) | Le code : contre-épreuve des contrôles, sonde de collision, file de push, garde de souillure (aucun contact avec un hôte inconnu après la lecture d'un contenu tiers), lint du registre de décisions et des leçons, hook qui refuse une restitution incomplète |
| [`registers/`](registers/) | Les modèles de registres : décisions, leçons, routines |

## L'installation complète

1. Copier `template/CLAUDE.md` à la racine du projet, et l'adapter : il est fait pour être
   raccourci, pas complété.
2. Copier les skills utiles dans `.claude/skills/`. Commencer par `gate`, `decisions` et
   `capitalize`.
3. Créer `tasks/lessons.md`, `tasks/lessons_INDEX.md` et `DECISIONS.md` à partir de
   `registers/`.
4. Brancher les garde-fous : copier `guards/` à la racine et `guards/gates.example.json` vers
   `tools/gates.json`, puis suivre [`guards/README.md`](guards/README.md).

Le hook de compte rendu reconnaît des titres anglais : pour une restitution en français,
adapter `guards/hook_stop_report.py`.

Facultatif, pour qui travaille seul : un rôle d'allié qui regarde aussi ce que la demande ne dit
pas (l'argent, une échéance, une idée à peine formulée). C'est la skill `second` et un petit
hook ; voir [`guards/README.md`](guards/README.md#optional-the-second).

La méthode ne se règle pas en une fois. Elle grandit d'une correction à la suivante : chaque
erreur corrigée devient une règle écrite.

## Ce que ce dépôt n'est pas

Ce n'est ni un produit, ni un service, ni un conseil. Les fichiers sont fournis tels quels,
sans garantie d'aucune sorte. Ils décrivent une manière de travailler qui a tenu sur un projet,
mené par une seule personne avec plusieurs sessions en parallèle dans un même dossier de travail,
sur une seule machine ; une équipe devra adapter le registre et la forme de la restitution. Si
chaque session a son propre worktree, la sonde de collision compte moins ; la file de push reste
utile aux sessions qui partagent une branche.

## Licences et marque

- Le code (`guards/` et les scripts Python de `skills/`) : [MIT](LICENSE).
- Les textes (méthode, skills, modèles) : [Creative Commons Attribution 4.0](LICENSE-docs). Vous
  pouvez les reprendre, les adapter et les diffuser, y compris commercialement, à condition de
  citer l'auteur et d'indiquer vos modifications.
- Auteur : Hakan Kaynar. Les modifications sont listées dans l'historique des commits.
- **Kalisme** est une marque enregistrée en Suisse ; aucune des deux licences n'accorde de droit
  sur ce nom.
- Claude et Claude Code sont des marques d'Anthropic. Ce dépôt est indépendant : il n'est ni
  affilié à Anthropic, ni approuvé par elle.
