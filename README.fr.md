# Méthode de travail avec Claude Code · la rigueur d'abord

*[English version](README.md)* · La méthode elle-même (principes, skills, code) est rédigée en anglais ; ce texte en donne la présentation en français.

Un assistant de code peut se tromper avec assurance. Il annonce « c'est fait » sur un fichier qu'il
n'a pas relu, rend un test vert qui ne pouvait pas échouer, ou tranche à la place de l'humain
une question qui ne lui appartenait pas. Cette méthode cherche à ce que **chaque affirmation soit prouvée, chaque erreur devienne un
garde-fou, et chaque décision revienne à celui qui doit la prendre.**

Elle est née de la construction et de l'exploitation de
[Kalisme](https://kalisme.com/?via=github), une application iOS et Android, et elle est mise ici à la disposition de tous, gratuitement. Rien du projet
lui-même ne s'y trouve : seulement la manière de travailler, réécrite pour s'appliquer à
n'importe quel projet.

## Les sept mécanismes

1. **Vérifier avant d'affirmer.** Toute affirmation se prouve par une commande, y compris le
   compte rendu de l'assistant lui-même : « écrit », « commité », « poussé » et « en ligne » sont quatre états,
   chacun avec sa preuve.
2. **Des gates qui ont fait la preuve qu'ils savent échouer.** Un contrôle automatique n'est
   accepté qu'après sa contre-épreuve : on injecte le défaut, il doit passer au rouge. Chaque
   gate déclare ce qu'il ne couvre pas.
3. **Chaque correction devient une leçon, chaque leçon qui revient devient un gate.** Les
   leçons sont datées, rangées par thème, et lues par domaine plutôt qu'en entier.
4. **Un registre de décisions.** Ce que l'assistant peut mesurer ou faire est du travail ; seuls
   l'irréversible et l'externe reviennent au responsable, par écrit, avec une sonde, une
   recommandation, et un défaut daté quand la décision est réversible.
5. **Une restitution de forme constante.** À l'objectif atteint, toujours trois sections : ce
   qui est fait et où c'est arrivé, ce qu'il reste et qui le tient, ce qu'il faut trancher.
6. **Capitaliser, et lever les yeux.** Chaque objectif atteint pose deux questions : une
   méthode réutilisable est-elle née (et devient-elle une skill) ? Qu'y a-t-il au-delà de la
   demande que le responsable ne voit pas encore (le rôle du « Second ») ?
7. **Plusieurs sessions, un seul dépôt.** Sonde de collision avant chaque chantier, commits
   ciblés, jamais d'action sur ce qu'une autre session tient.

Le **responsable**, dans tout le dépôt, est la personne qui dirige le projet et à qui
reviennent les décisions. Les fichiers destinés à l'assistant parlent à la première
personne (« je ») et s'adressent au responsable (« tu »).

Le détail, et le pourquoi de chacun : [`method/PRINCIPLES.md`](method/PRINCIPLES.md).

## Ce que contient le dépôt

| Dossier | Contenu |
|---|---|
| [`method/`](method/) | Les principes, classés par mécanisme |
| [`template/CLAUDE.md`](template/CLAUDE.md) | Un `CLAUDE.md` de départ, avec les règles d'or rendues génériques |
| [`skills/`](skills/) | Les skills de la méthode, prêtes à copier dans `.claude/skills/` |
| [`guards/`](guards/) | Le code des garde-fous : contre-épreuve des gates, lint du registre de décisions et des leçons, hook qui refuse une restitution incomplète |
| [`registers/`](registers/) | Les modèles de registres : décisions, leçons, routines |

## Démarrer

1. Copier `template/CLAUDE.md` à la racine du projet, et l'adapter : il est fait pour être
   raccourci, pas complété.
2. Copier les skills utiles dans `.claude/skills/`. Commencer par `gate`, `decisions` et
   `capitalize`.
3. Créer `tasks/lessons.md`, `tasks/lessons_INDEX.md` et `DECISIONS.md` à partir de
   `registers/`.
4. Brancher les garde-fous : copier `guards/` à la racine et
   `guards/gates.example.json` vers `tools/gates.json`, puis suivre
   [`guards/README.md`](guards/README.md).

Le hook de compte rendu reconnaît les titres anglais (« What I did », « What remains ») : un compte rendu rédigé en français n'est donc pas contrôlé tant que `guards/hook_stop_report.py` n'est pas adapté.

La méthode ne se règle pas en une fois. Elle grandit d'une correction à la suivante, et c'est
précisément le but : chaque erreur corrigée devient une règle écrite.

## Ce que ce dépôt n'est pas

Ce n'est ni un produit, ni un service, ni un conseil. Les fichiers sont fournis tels quels,
sans garantie d'aucune sorte. Ils décrivent une manière de travailler qui a tenu sur un
projet ; ils demandent à être adaptés au vôtre.

## Mises à jour

Le dépôt est mis à jour quand la méthode évolue. Chaque version est relue avant d'être
publiée.

## Licences et marque

- Le code (`guards/` et les scripts Python de `skills/`) est sous licence [MIT](LICENSE).
- Les textes (méthode, skills, modèles) sont sous licence
  [Creative Commons Attribution 4.0](LICENSE-docs) : vous pouvez les reprendre, les adapter
  et les diffuser, y compris commercialement, à condition de citer l'auteur et d'indiquer
  vos modifications.
- Auteur : Hakan Kaynar.
- **Kalisme** est une marque enregistrée en Suisse. Aucune des deux licences n'accorde de
  droit sur ce nom : il ne peut pas servir à nommer un projet dérivé.
