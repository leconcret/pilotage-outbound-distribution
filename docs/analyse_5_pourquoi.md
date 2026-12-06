# Analyse des causes racines – méthode des 5 pourquoi

Période analysée : commandes du 1er juin au 30 novembre 2026 (9 222 commandes, 1 877 camions).
Chaque « pourquoi » s'appuie sur un chiffre lu dans le tableau de bord Power BI ou dans `sql/02_kpi.sql`.

---

## Problème 1 – L'OTIF chute à 69,4 % en octobre (objectif 95 %)

| # | Pourquoi ? | Constat chiffré |
| --- | --- | --- |
| 1 | Pourquoi l'OTIF chute-t-il en octobre ? | La part de commandes livrées à l'heure reste stable (93,9 %) ; c'est la part de commandes **complètes** qui s'effondre : In Full à 73,8 % contre 91,7 à 93,1 % les autres mois. |
| 2 | Pourquoi les commandes sont-elles incomplètes ? | Le motif d'écart dominant est la **rupture de stock** : 623 lignes sur 6 mois, 20 352 cartons manquants, soit plus de 80 % des cartons non livrés. |
| 3 | Pourquoi ces ruptures en octobre ? | Elles touchent presque uniquement la famille **Culinaire** : 22 % des lignes culinaires en rupture en octobre, contre moins de 1 % les autres mois. 307 commandes d'octobre sur 1 486 sont touchées. |
| 4 | Pourquoi la famille Culinaire est-elle en rupture ? | Le réapprovisionnement n'a pas suivi la demande : la couverture de stock de ces références n'est pas pilotée (hypothèse à confirmer avec les achats). |
| 5 | Pourquoi la couverture n'est-elle pas pilotée ? | **Cause racine :** absence de stock de sécurité et d'alerte de couverture sur les références à forte rotation. |

**Actions proposées**
- Définir un stock de sécurité sur les 12 références culinaires.
- Ajouter au tableau de bord un indicateur de couverture de stock (en jours) avec seuil d'alerte.
- Prévenir les clients dès qu'une rupture est connue (livraison partielle annoncée plutôt que subie).

---

## Problème 2 – 30,3 % de départs en retard chez Rapid Cargo CI

| # | Pourquoi ? | Constat chiffré |
| --- | --- | --- |
| 1 | Pourquoi 15,1 % des camions partent-ils en retard (objectif 5 %) ? | Un transporteur concentre le problème : **Rapid Cargo CI à 30,3 %** de départs en retard, contre 8,1 % à 15,5 % pour les cinq autres. |
| 2 | Pourquoi Rapid Cargo CI part-il en retard ? | Ses camions **se présentent en retard au quai** : 30 % d'arrivées tardives, contre 2,6 % à 8,6 % pour les autres. |
| 3 | Pourquoi est-ce la première cause de retard ? | « Arrivée tardive du camion » représente **122 retards sur 284 (43 %)** ; Rapid Cargo CI en cause à lui seul **82 (67 %)**, alors qu'il ne transporte que 17,6 % des camions. |
| 4 | Pourquoi ce transporteur n'est-il pas recadré ? | Sa ponctualité n'est pas suivie de façon régulière : aucun indicateur par transporteur n'existait avant ce tableau de bord. |
| 5 | Pourquoi n'y a-t-il pas de suivi ? | **Cause racine :** absence de revue de performance transporteur et de clause de pénalité liée à la ponctualité. |

**Actions proposées**
- Revue mensuelle de performance transporteur, avec le visuel « Départs en retard par transporteur ».
- Clause de pénalité ou de bonus/malus sur le taux de présentation à l'heure.
- Réallouer une partie des volumes de Rapid Cargo CI vers Golfe Routier (8,1 %) ou Trans Lagune Express (10,9 %).

---

## Problème 3 – Le lundi concentre les retards (21,9 %)

| # | Pourquoi ? | Constat chiffré |
| --- | --- | --- |
| 1 | Pourquoi le lundi est-il le pire jour ? | 21,9 % de départs en retard le lundi, contre 9,8 % le jeudi. |
| 2 | Pourquoi ? | Le lundi est le jour le plus chargé : **17,7 camions** en moyenne, contre 12,5 le mercredi ; les quais sont occupés à 55 % contre 37 à 39 % en milieu de semaine. |
| 3 | Pourquoi ce pic de volume ? | Les commandes reçues le vendredi et le samedi sont toutes expédiées le lundi (pas d'expédition le week-end). |
| 4 | Pourquoi cela crée-t-il des retards ? | La préparation n'est pas terminée à temps et les quais sont saturés : « Préparation non terminée » (69) et « Quai indisponible » (68) sont les 2e et 3e causes de retard. |
| 5 | Pourquoi la capacité n'est-elle pas adaptée ? | **Cause racine :** les effectifs et les créneaux de quai sont dimensionnés de façon identique tous les jours, sans tenir compte du pic du lundi. |

**Actions proposées**
- Renforcer l'équipe de préparation le lundi matin ou préparer une partie des commandes le samedi.
- Planifier les créneaux de quai en fonction du volume prévu, avec des créneaux étalés dès 6 h le lundi.
- Proposer aux clients du vendredi une livraison le mardi pour lisser la charge.

---

## Piste complémentaire – Remplissage des camions

Les semi-remorques sont remplies à 97,3 %, mais les **porteurs (63,3 %)** et les **fourgons (58,2 %)** partent largement vides. Regrouper les petites commandes d'une même région sur un seul camion, ou les décaler d'un jour quand le délai promis le permet, réduirait le nombre de camions et le coût de transport.