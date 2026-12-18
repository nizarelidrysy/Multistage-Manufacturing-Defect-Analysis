# Décisions de nettoyage

## Principes
- Les données brutes ne sont jamais modifiées.
- Aucune ligne n'est supprimée.
- Une valeur invalide devient manquante (NaN). Elle n'est pas remplacée par une estimation.
- Une valeur rare n'est pas considérée comme fausse sans preuve.

## Règles

### R1 : Convertir time_stamp en date
- Raison : la colonne est lue comme du texte.

### R2 : Garder les 14 horodatages dupliqués et les marquer
- Raison : l'heure est la même, mais les mesures sont différentes.

### R3 : Setpoints de Stage 1 égaux à 0 -> NaN (840 cellules)
- Raison : les 15 cibles et les 15 mesures valent 0 en même temps sur 56 lignes.
- Risque évité : calculer une fausse erreur de 0.

### R4 : Mesures inférieures à 0,01 mm -> NaN (78 732 cellules, 18,63 %)
- Raison : une dimension ne peut pas être négative, et un zéro indique probablement une absence de mesure.
- Cas particulier : Stage 2 Measurement6 a une cible de 0,01 mm. Sur 162 de ses 191 valeurs concernées, les 14 autres mesures de Stage 2 sont aussi invalides.

### R5 : Feeders des Machines 2 et 3 égaux à 0 -> NaN (18 cellules)
- Raison : la valeur tombe à 0 pendant une seule ligne, puis redevient normale.

### R6 : Combiner Temperature1 égale à 45,3 -> NaN (3 cellules)
- Raison : une chute de 70 degrés pendant 3 secondes est physiquement peu crédible.

### R7 : Retirer Machine4.Temperature4
- Raison : elle est identique à Machine4.Pressure sur toutes les lignes.
- Aucune information n'est perdue, car Machine4.Pressure est conservée.

### R8 : Garder les outliers IQR et le démarrage de la Machine 4
- Raison : ces valeurs durent dans le temps et semblent être de vraies variations.

## Limites
- Les notes ne confirment pas la signification des zéros : c'est une hypothèse.
- Quatre mesures ont moins de 50 % de valeurs utilisables : Stage 1 Measurement5, 7 et 11, et Stage 2 Measurement4.
- Certaines valeurs positives semblent calculées par interpolation. Elles sont conservées.
- D'autres chutes partielles des feeders sont conservées, car leur cause est inconnue.