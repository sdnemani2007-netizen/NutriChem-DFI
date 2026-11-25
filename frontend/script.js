/* ==========================================================================
   Explainable Drug-Food Interaction Hub — Modular Vanilla JS Engine
   ========================================================================== */

(() => {
  'use strict';

  /* ------------------------------------------------------------------------
     1. 2D Molecular Graph Definitions (Coordinates, Bonds, Attention Hotspots)
     Coordinate space: 340 x 215
     ------------------------------------------------------------------------ */
  const MOLECULES = {
    atorvastatin: {
      name: 'Atorvastatin',
      formula: 'C₃₃H₃₅FN₂O₅',
      roleLabel: 'DRUG SUBSTRATE • HMG-COA REDUCTASE INHIBITOR',
      atoms: [
        // Central Pyrrole Ring (0-4)
        { id: 0, x: 132, y: 130, label: 'N', att: 0.72, note: 'Pyrrole N1 linker to HMG-like heptanoic chain' },
        { id: 1, x: 108, y: 114, label: '', att: 0.35 },
        { id: 2, x: 116, y: 86, label: '', att: 0.42 },
        { id: 3, x: 148, y: 86, label: '', att: 0.50 },
        { id: 4, x: 156, y: 114, label: '', att: 0.48 },
        // Isopropyl on C2 (5-7)
        { id: 5, x: 82, y: 122, label: '', att: 0.25 },
        { id: 6, x: 66, y: 104, label: '', att: 0.18 },
        { id: 7, x: 66, y: 142, label: '', att: 0.18 },
        // Phenylamide on C3 (8-16)
        { id: 8, x: 96, y: 64, label: '', att: 0.45 },
        { id: 9, x: 100, y: 38, label: 'O', att: 0.56, note: 'Carboxamide carbonyl oxygen' },
        { id: 10, x: 70, y: 72, label: 'NH', att: 0.52 },
        { id: 11, x: 46, y: 58, label: '', att: 0.28 },
        { id: 12, x: 46, y: 32, label: '', att: 0.22 },
        { id: 13, x: 24, y: 20, label: '', att: 0.18 },
        { id: 14, x: 4, y: 32, label: '', att: 0.18 },
        { id: 15, x: 4, y: 58, label: '', att: 0.20 },
        { id: 16, x: 24, y: 70, label: '', att: 0.22 },
        // 4-Fluorophenyl on C4 (17-23)
        { id: 17, x: 166, y: 60, label: '', att: 0.58 },
        { id: 18, x: 166, y: 34, label: '', att: 0.60 },
        { id: 19, x: 188, y: 22, label: '', att: 0.65 },
        { id: 20, x: 210, y: 34, label: '', att: 0.78, note: 'Para-fluorophenyl CYP3A4 oxidation ring' },
        { id: 21, x: 210, y: 60, label: '', att: 0.62 },
        { id: 22, x: 188, y: 72, label: '', att: 0.55 },
        { id: 23, x: 234, y: 22, label: 'F', att: 0.80, note: '4-Fluoro substituent blocking rapid para-hydroxylation' },
        // Phenyl on C5 (24-29)
        { id: 24, x: 184, y: 110, label: '', att: 0.44 },
        { id: 25, x: 206, y: 96, label: '', att: 0.40 },
        { id: 26, x: 228, y: 110, label: '', att: 0.38 },
        { id: 27, x: 228, y: 136, label: '', att: 0.34 },
        { id: 28, x: 206, y: 150, label: '', att: 0.34 },
        { id: 29, x: 184, y: 136, label: '', att: 0.40 },
        // Dihydroxyheptanoic acid tail from N1 (30-39)
        { id: 30, x: 132, y: 160, label: '', att: 0.65 },
        { id: 31, x: 158, y: 174, label: '', att: 0.68 },
        { id: 32, x: 184, y: 160, label: '', att: 0.84, note: 'C5 β-hydroxy acid metabolic site (CYP3A4)' },
        { id: 33, x: 210, y: 174, label: '', att: 0.90, note: 'Chiral diol lactonization pocket' },
        { id: 34, x: 210, y: 200, label: 'OH', att: 0.92, note: 'δ-Hydroxyl pharmacophore group' },
        { id: 35, x: 236, y: 160, label: '', att: 0.82 },
        { id: 36, x: 262, y: 174, label: '', att: 0.88, note: 'β-Hydroxyl HMG-CoA mimic group' },
        { id: 37, x: 262, y: 200, label: 'OH', att: 0.90, note: 'β-Hydroxyl hydrogen-bond donor' },
        { id: 38, x: 288, y: 160, label: '', att: 0.84 },
        { id: 39, x: 288, y: 134, label: 'O', att: 0.80 },
        { id: 40, x: 314, y: 174, label: 'OH', att: 0.82, note: 'Terminal carboxylic acid (OATP1B1 uptake)' }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 2], [2, 3, 1], [3, 4, 2], [4, 0, 1],
        [1, 5, 1], [5, 6, 1], [5, 7, 1],
        [2, 8, 1], [8, 9, 2], [8, 10, 1], [10, 11, 1],
        [11, 12, 2], [12, 13, 1], [13, 14, 2], [14, 15, 1], [15, 16, 2], [16, 11, 1],
        [3, 17, 1], [17, 18, 2], [18, 19, 1], [19, 20, 2], [20, 21, 1], [21, 22, 2], [22, 17, 1], [20, 23, 1],
        [4, 24, 1], [24, 25, 2], [25, 26, 1], [26, 27, 2], [27, 28, 1], [28, 29, 2], [29, 24, 1],
        [0, 30, 1], [30, 31, 1], [31, 32, 1], [32, 33, 1], [33, 34, 1], [33, 35, 1], [35, 36, 1], [36, 37, 1], [36, 38, 1], [38, 39, 2], [38, 40, 1]
      ]
    },

    warfarin: {
      name: 'Warfarin',
      formula: 'C₁₉H₁₆O₄',
      roleLabel: 'DRUG SUBSTRATE • VKORC1 ANTAGONIST',
      atoms: [
        // Coumarin Benzene Ring A (0-5)
        { id: 0, x: 76, y: 76, label: '', att: 0.42 },
        { id: 1, x: 102, y: 91, label: '', att: 0.65 },
        { id: 2, x: 102, y: 121, label: '', att: 0.68 },
        { id: 3, x: 76, y: 136, label: '', att: 0.44 },
        { id: 4, x: 50, y: 121, label: '', att: 0.30 },
        { id: 5, x: 50, y: 91, label: '', att: 0.32 },
        // Pyran-2-one Ring B (6-9)
        { id: 6, x: 128, y: 76, label: '', att: 0.90, note: 'C4 enol carbon (VKORC1 active-site mimic)' },
        { id: 7, x: 154, y: 91, label: '', att: 0.88, note: 'C3 bridge connecting chiral benzylic center' },
        { id: 8, x: 154, y: 121, label: '', att: 0.91, note: 'C2 lactone carbonyl carbon' },
        { id: 9, x: 128, y: 136, label: 'O', att: 0.84, note: 'Coumarin ring oxygen' },
        // Substituents on Coumarin (10-11)
        { id: 10, x: 128, y: 46, label: 'OH', att: 0.96, note: '4-Hydroxycoumarin acidic enol (pKa 5.1) — key VKORC1 anchor' },
        { id: 11, x: 180, y: 136, label: 'O', att: 0.92, note: '2-Oxo lactone carbonyl H-bond acceptor' },
        // Acetonylbenzyl side chain (12-22)
        { id: 12, x: 184, y: 80, label: '', att: 0.72, note: 'Chiral C9 stereocenter (S-warfarin 4x potency)' },
        { id: 13, x: 196, y: 52, label: '', att: 0.56 },
        { id: 14, x: 224, y: 46, label: '', att: 0.68 },
        { id: 15, x: 230, y: 18, label: 'O', att: 0.74, note: 'Acetonyl ketone oxygen' },
        { id: 16, x: 250, y: 60, label: '', att: 0.42 },
        // Phenyl Ring C (17-22)
        { id: 17, x: 212, y: 98, label: '', att: 0.54 },
        { id: 18, x: 238, y: 83, label: '', att: 0.45 },
        { id: 19, x: 264, y: 98, label: '', att: 0.40 },
        { id: 20, x: 264, y: 128, label: '', att: 0.36 },
        { id: 21, x: 238, y: 143, label: '', att: 0.38 },
        { id: 22, x: 212, y: 128, label: '', att: 0.46 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 2], [2, 3, 1], [3, 4, 2], [4, 5, 1], [5, 0, 2],
        [1, 6, 1], [6, 7, 2], [7, 8, 1], [8, 9, 1], [9, 2, 1],
        [6, 10, 1], [8, 11, 2],
        [7, 12, 1], [12, 13, 1], [13, 14, 1], [14, 15, 2], [14, 16, 1],
        [12, 17, 1], [17, 18, 2], [18, 19, 1], [19, 20, 2], [20, 21, 1], [21, 22, 2], [22, 17, 1]
      ]
    },

    ciprofloxacin: {
      name: 'Ciprofloxacin',
      formula: 'C₁₇H₁₈FN₃O₃',
      roleLabel: 'DRUG SUBSTRATE • FLUOROQUINOLONE ANTIBIOTIC',
      atoms: [
        // Piperazine 6-ring on left (0-5)
        { id: 0, x: 30, y: 94, label: '', att: 0.25 },
        { id: 1, x: 54, y: 80, label: 'HN', att: 0.34, note: 'Secondary piperazine amine' },
        { id: 2, x: 78, y: 94, label: '', att: 0.30 },
        { id: 3, x: 78, y: 122, label: 'N', att: 0.40 },
        { id: 4, x: 54, y: 136, label: '', att: 0.26 },
        { id: 5, x: 30, y: 122, label: '', att: 0.22 },
        // Quinolone Benzene Ring (6-11)
        { id: 6, x: 106, y: 108, label: '', att: 0.42 },
        { id: 7, x: 106, y: 78, label: '', att: 0.48 },
        { id: 8, x: 132, y: 63, label: '', att: 0.58 },
        { id: 9, x: 158, y: 78, label: '', att: 0.66 },
        { id: 10, x: 158, y: 108, label: '', att: 0.64 },
        { id: 11, x: 132, y: 123, label: '', att: 0.46 },
        // Fluorine at C6 (12)
        { id: 12, x: 132, y: 34, label: 'F', att: 0.64, note: '6-Fluoro substituent enhancing gyrase affinity' },
        // Pyridone Ring (13-16)
        { id: 13, x: 184, y: 63, label: '', att: 0.94, note: 'C4 keto carbon of β-keto acid chelation pocket' },
        { id: 14, x: 210, y: 78, label: '', att: 0.92, note: 'C3 position bearing chelating carboxyl' },
        { id: 15, x: 210, y: 108, label: '', att: 0.68 },
        { id: 16, x: 184, y: 123, label: 'N', att: 0.56 },
        // 4-Oxo & 3-Carboxylic acid chelation pocket (17-20)
        { id: 17, x: 184, y: 34, label: 'O', att: 0.98, note: '4-Oxo oxygen donor — primary Ca²⁺ / Mg²⁺ chelation ligand' },
        { id: 18, x: 238, y: 63, label: '', att: 0.94 },
        { id: 19, x: 238, y: 34, label: 'O', att: 0.96, note: '3-Carboxyl carbonyl oxygen — forms bidentate Ca²⁺ ring' },
        { id: 20, x: 266, y: 78, label: 'OH', att: 0.95, note: '3-Carboxylic acid hydroxyl (deprotonates to coordinate Ca²⁺)' },
        // Cyclopropyl at N1 (21-23)
        { id: 21, x: 184, y: 152, label: '', att: 0.35 },
        { id: 22, x: 166, y: 178, label: '', att: 0.22 },
        { id: 23, x: 202, y: 178, label: '', att: 0.22 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1], [4, 5, 1], [5, 0, 1],
        [3, 6, 1], [6, 7, 2], [7, 8, 1], [8, 9, 2], [9, 10, 1], [10, 11, 2], [11, 6, 1],
        [8, 12, 1],
        [9, 13, 1], [13, 14, 1], [14, 15, 2], [15, 16, 1], [16, 10, 1],
        [13, 17, 2], [14, 18, 1], [18, 19, 2], [18, 20, 1],
        [16, 21, 1], [21, 22, 1], [22, 23, 1], [23, 21, 1]
      ]
    },

    ferrous_sulfate: {
      name: 'Ferrous Sulfate (Fe²⁺)',
      formula: 'FeSO₄ • 7H₂O',
      roleLabel: 'DRUG SUPPLEMENT • NON-HEME IRON DONOR',
      atoms: [
        { id: 0, x: 112, y: 108, label: 'Fe²⁺', att: 0.97, note: 'Soluble ferrous iron cation absorbed via duodenal DMT1' },
        { id: 1, x: 112, y: 54, label: 'OH₂', att: 0.72, note: 'Axial aqua ligand' },
        { id: 2, x: 112, y: 162, label: 'OH₂', att: 0.72, note: 'Axial aqua ligand' },
        { id: 3, x: 58, y: 108, label: 'H₂O', att: 0.68, note: 'Equatorial hydration shell' },
        { id: 4, x: 166, y: 108, label: 'OH₂', att: 0.76, note: 'Exchangeable water site for ascorbate coordination' },
        // Sulfate Counterion (5-9)
        { id: 5, x: 254, y: 108, label: 'S', att: 0.36, note: 'Tetrahedral sulfate counter-anion' },
        { id: 6, x: 254, y: 68, label: 'O', att: 0.30 },
        { id: 7, x: 254, y: 148, label: 'O', att: 0.30 },
        { id: 8, x: 216, y: 108, label: 'O⁻', att: 0.42 },
        { id: 9, x: 292, y: 108, label: 'O⁻', att: 0.38 }
      ],
      bonds: [
        [0, 1, 3], [0, 2, 3], [0, 3, 3], [0, 4, 3],
        [5, 6, 2], [5, 7, 2], [5, 8, 1], [5, 9, 1]
      ]
    },

    ibuprofen: {
      name: 'Ibuprofen',
      formula: 'C₁₃H₁₈O₂',
      roleLabel: 'DRUG SUBSTRATE • NON-SELECTIVE COX INHIBITOR',
      atoms: [
        // Isobutyl chain left (0-3)
        { id: 0, x: 34, y: 78, label: '', att: 0.18 },
        { id: 1, x: 60, y: 94, label: '', att: 0.24 },
        { id: 2, x: 46, y: 122, label: '', att: 0.18 },
        { id: 3, x: 88, y: 78, label: '', att: 0.30 },
        // Central Phenyl Ring (4-9)
        { id: 4, x: 116, y: 94, label: '', att: 0.42 },
        { id: 5, x: 142, y: 78, label: '', att: 0.46 },
        { id: 6, x: 168, y: 94, label: '', att: 0.50 },
        { id: 7, x: 168, y: 124, label: '', att: 0.55 },
        { id: 8, x: 142, y: 140, label: '', att: 0.46 },
        { id: 9, x: 116, y: 124, label: '', att: 0.40 },
        // Propionic Acid right (10-14)
        { id: 10, x: 196, y: 140, label: '', att: 0.68, note: 'α-Methyl chiral center' },
        { id: 11, x: 196, y: 170, label: '', att: 0.48 },
        { id: 12, x: 224, y: 124, label: '', att: 0.82, note: 'Carboxyl carbon (pKa 4.9)' },
        { id: 13, x: 224, y: 94, label: 'O', att: 0.85, note: 'Carboxylic carbonyl oxygen' },
        { id: 14, x: 252, y: 140, label: 'OH', att: 0.88, note: 'Acidic carboxyl group driving local gastric COX-1 interaction' }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 1], [1, 3, 1], [3, 4, 1],
        [4, 5, 2], [5, 6, 1], [6, 7, 2], [7, 8, 1], [8, 9, 2], [9, 4, 1],
        [7, 10, 1], [10, 11, 1], [10, 12, 1], [12, 13, 2], [12, 14, 1]
      ]
    },

    metformin: {
      name: 'Metformin',
      formula: 'C₄H₁₁N₅',
      roleLabel: 'DRUG SUBSTRATE • BIGUANIDE ANTIHYPERGLYCEMIC',
      atoms: [
        { id: 0, x: 46, y: 74, label: 'H₃C', att: 0.28 },
        { id: 1, x: 82, y: 94, label: 'N', att: 0.68, note: 'Dimethyl-substituted terminal amine' },
        { id: 2, x: 46, y: 116, label: 'H₃C', att: 0.28 },
        { id: 3, x: 118, y: 74, label: '', att: 0.78 },
        { id: 4, x: 118, y: 38, label: 'NH', att: 0.84, note: 'Conjugated imine nitrogen (OCT1 cationic recognition)' },
        { id: 5, x: 154, y: 94, label: 'NH', att: 0.88, note: 'Central biguanide bridge' },
        { id: 6, x: 190, y: 74, label: '', att: 0.80 },
        { id: 7, x: 190, y: 38, label: 'NH', att: 0.86, note: 'Protonated guanidinium imine (pKa 11.5)' },
        { id: 8, x: 226, y: 94, label: 'NH₂', att: 0.82, note: 'Terminal biguanide amine' }
      ],
      bonds: [
        [0, 1, 1], [2, 1, 1], [1, 3, 1], [3, 4, 2], [3, 5, 1], [5, 6, 1], [6, 7, 2], [6, 8, 1]
      ]
    },

    levothyroxine: {
      name: 'Levothyroxine (T₄)',
      formula: 'C₁₅H₁₁I₄NO₄',
      roleLabel: 'DRUG SUBSTRATE • SYNTHETIC THYROID HORMONE',
      atoms: [
        // Outer phenolic ring (0-5)
        { id: 0, x: 64, y: 94, label: '', att: 0.56 },
        { id: 1, x: 90, y: 78, label: '', att: 0.62 },
        { id: 2, x: 116, y: 94, label: '', att: 0.70 },
        { id: 3, x: 116, y: 124, label: '', att: 0.62 },
        { id: 4, x: 90, y: 140, label: '', att: 0.56 },
        { id: 5, x: 64, y: 124, label: '', att: 0.64 },
        { id: 6, x: 36, y: 140, label: 'HO', att: 0.82, note: '4\'-Phenolic hydroxyl (chelation / polyphenol binding)' },
        { id: 7, x: 90, y: 48, label: 'I', att: 0.48 },
        { id: 8, x: 90, y: 170, label: 'I', att: 0.48 },
        // Ether oxygen bridge (9)
        { id: 9, x: 144, y: 78, label: 'O', att: 0.72, note: 'Diphenyl ether bridge' },
        // Inner ring (10-15)
        { id: 10, x: 170, y: 94, label: '', att: 0.58 },
        { id: 11, x: 196, y: 78, label: '', att: 0.52 },
        { id: 12, x: 222, y: 94, label: '', att: 0.54 },
        { id: 13, x: 222, y: 124, label: '', att: 0.52 },
        { id: 14, x: 196, y: 140, label: '', att: 0.52 },
        { id: 15, x: 170, y: 124, label: '', att: 0.54 },
        { id: 16, x: 196, y: 48, label: 'I', att: 0.46 },
        { id: 17, x: 196, y: 170, label: 'I', att: 0.46 },
        // Alanine chain (18-22)
        { id: 18, x: 248, y: 140, label: '', att: 0.66 },
        { id: 19, x: 274, y: 124, label: '', att: 0.84, note: 'α-Amino acid zwitterion' },
        { id: 20, x: 274, y: 156, label: 'NH₂', att: 0.86, note: 'Primary amine cation-exchange site' },
        { id: 21, x: 302, y: 140, label: '', att: 0.86 },
        { id: 22, x: 302, y: 170, label: 'O', att: 0.84 },
        { id: 23, x: 326, y: 124, label: 'OH', att: 0.88, note: 'Carboxylate luminal absorption group' }
      ],
      bonds: [
        [0, 1, 2], [1, 2, 1], [2, 3, 2], [3, 4, 1], [4, 5, 2], [5, 0, 1],
        [5, 6, 1], [1, 7, 1], [4, 8, 1], [2, 9, 1], [9, 10, 1],
        [10, 11, 2], [11, 12, 1], [12, 13, 2], [13, 14, 1], [14, 15, 2], [15, 10, 1],
        [11, 16, 1], [14, 17, 1], [13, 18, 1], [18, 19, 1], [19, 20, 1], [19, 21, 1], [21, 22, 2], [21, 23, 1]
      ]
    },

    lisinopril: {
      name: 'Lisinopril',
      formula: 'C₂₁H₃₁N₃O₅',
      roleLabel: 'DRUG SUBSTRATE • ACE INHIBITOR',
      atoms: [
        // Phenyl left (0-5)
        { id: 0, x: 32, y: 92, label: '', att: 0.28 },
        { id: 1, x: 56, y: 78, label: '', att: 0.30 },
        { id: 2, x: 80, y: 92, label: '', att: 0.36 },
        { id: 3, x: 80, y: 120, label: '', att: 0.32 },
        { id: 4, x: 56, y: 134, label: '', att: 0.28 },
        { id: 5, x: 32, y: 120, label: '', att: 0.26 },
        // Ethyl linker + Carboxyl zinc-binder (6-11)
        { id: 6, x: 106, y: 78, label: '', att: 0.44 },
        { id: 7, x: 130, y: 92, label: '', att: 0.56 },
        { id: 8, x: 156, y: 78, label: '', att: 0.84, note: 'Zinc-coordinating carboxylate center' },
        { id: 9, x: 156, y: 48, label: 'COOH', att: 0.90, note: 'ACE catalytic Zn²⁺ binding carboxyl' },
        { id: 10, x: 182, y: 92, label: 'NH', att: 0.76 },
        // Lysyl chain + Amide (11-16)
        { id: 11, x: 208, y: 78, label: '', att: 0.68 },
        { id: 12, x: 208, y: 48, label: 'C₄H₈NH₂', att: 0.52, note: 'Lysine side chain' },
        { id: 13, x: 234, y: 92, label: '', att: 0.72 },
        { id: 14, x: 234, y: 62, label: 'O', att: 0.70 },
        // Proline 5-ring (15-20)
        { id: 15, x: 262, y: 106, label: 'N', att: 0.74 },
        { id: 16, x: 288, y: 92, label: '', att: 0.54 },
        { id: 17, x: 308, y: 114, label: '', att: 0.44 },
        { id: 18, x: 294, y: 140, label: '', att: 0.48 },
        { id: 19, x: 266, y: 134, label: '', att: 0.68 },
        { id: 20, x: 244, y: 158, label: 'COOH', att: 0.84, note: 'C-terminal proline carboxylate (renal ACE axis)' }
      ],
      bonds: [
        [0, 1, 2], [1, 2, 1], [2, 3, 2], [3, 4, 1], [4, 5, 2], [5, 0, 1],
        [2, 6, 1], [6, 7, 1], [7, 8, 1], [8, 9, 1], [8, 10, 1], [10, 11, 1],
        [11, 12, 1], [11, 13, 1], [13, 14, 2], [13, 15, 1],
        [15, 16, 1], [16, 17, 1], [17, 18, 1], [18, 19, 1], [19, 15, 1], [19, 20, 1]
      ]
    },

    amoxicillin: {
      name: 'Amoxicillin',
      formula: 'C₁₆H₁₉N₃O₅S',
      roleLabel: 'DRUG SUBSTRATE • β-LACTAM AMINOPENICILLIN',
      atoms: [
        // p-Hydroxyphenyl (0-6)
        { id: 0, x: 56, y: 92, label: '', att: 0.34 },
        { id: 1, x: 82, y: 78, label: '', att: 0.36 },
        { id: 2, x: 108, y: 92, label: '', att: 0.42 },
        { id: 3, x: 108, y: 122, label: '', att: 0.38 },
        { id: 4, x: 82, y: 136, label: '', att: 0.36 },
        { id: 5, x: 56, y: 122, label: '', att: 0.34 },
        { id: 6, x: 30, y: 136, label: 'HO', att: 0.45 },
        // Glycine amide (7-11)
        { id: 7, x: 134, y: 78, label: '', att: 0.48 },
        { id: 8, x: 134, y: 48, label: 'NH₂', att: 0.56, note: 'α-Amino group (PEPT1 uptake recognition)' },
        { id: 9, x: 160, y: 92, label: '', att: 0.54 },
        { id: 10, x: 160, y: 62, label: 'O', att: 0.54 },
        { id: 11, x: 186, y: 106, label: 'NH', att: 0.56 },
        // β-Lactam 4-ring (12-15)
        { id: 12, x: 214, y: 94, label: '', att: 0.72 },
        { id: 13, x: 244, y: 94, label: '', att: 0.78, note: 'Strained β-lactam carbonyl (non-chelating with Ca²⁺)' },
        { id: 14, x: 244, y: 124, label: 'N', att: 0.70 },
        { id: 15, x: 214, y: 124, label: '', att: 0.64 },
        { id: 16, x: 256, y: 68, label: 'O', att: 0.76 },
        // Thiazolidine 5-ring (17-20)
        { id: 17, x: 228, y: 150, label: 'S', att: 0.42 },
        { id: 18, x: 260, y: 156, label: '', att: 0.38 },
        { id: 19, x: 274, y: 128, label: '', att: 0.52 },
        { id: 20, x: 304, y: 128, label: 'COOH', att: 0.62, note: 'Monodentate carboxyl (no chelation ring formed)' }
      ],
      bonds: [
        [0, 1, 2], [1, 2, 1], [2, 3, 2], [3, 4, 1], [4, 5, 2], [5, 0, 1], [5, 6, 1],
        [2, 7, 1], [7, 8, 1], [7, 9, 1], [9, 10, 2], [9, 11, 1], [11, 12, 1],
        [12, 13, 1], [13, 14, 1], [14, 15, 1], [15, 12, 1], [13, 16, 2],
        [15, 17, 1], [17, 18, 1], [18, 19, 1], [19, 14, 1], [19, 20, 1]
      ]
    },

    /* ---------------- FOOD BIOACTIVE PHYTOCHEMICALS & NUTRIENTS ---------------- */
    bergamottin: {
      name: 'Bergamottin (Furanocoumarin)',
      formula: 'C₂₁H₂₂O₄',
      roleLabel: 'FOOD BIOACTIVE • GRAPEFRUIT CYP3A4 INACTIVATOR',
      atoms: [
        // Furan 5-ring on left (0-2) fused to central benzene (3-8)
        { id: 0, x: 26, y: 108, label: '', att: 0.96, note: 'Furan C2=C3 double bond — epoxidized by CYP3A4 into covalent adduct' },
        { id: 1, x: 44, y: 84, label: '', att: 0.94, note: 'Furan reactive epoxidation site' },
        { id: 2, x: 44, y: 132, label: 'O', att: 0.88, note: 'Furan ring oxygen' },
        // Central Benzene Ring (3-8)
        { id: 3, x: 70, y: 94, label: '', att: 0.82 },
        { id: 4, x: 70, y: 122, label: '', att: 0.78 },
        { id: 5, x: 96, y: 78, label: '', att: 0.74 },
        { id: 6, x: 122, y: 94, label: '', att: 0.70 },
        { id: 7, x: 122, y: 122, label: '', att: 0.68 },
        { id: 8, x: 96, y: 138, label: '', att: 0.60 },
        // Right Pyran-2-one Coumarin Ring (9-12)
        { id: 9, x: 148, y: 78, label: '', att: 0.66 },
        { id: 10, x: 174, y: 94, label: '', att: 0.72 },
        { id: 11, x: 174, y: 122, label: '', att: 0.82, note: 'Coumarin lactone carbonyl' },
        { id: 12, x: 148, y: 138, label: 'O', att: 0.72 },
        { id: 13, x: 200, y: 138, label: 'O', att: 0.84, note: 'Lactone C=O stabilizing CYP3A4 heme pocket fit' },
        // 5-Geranyloxy side chain (14-21)
        { id: 14, x: 96, y: 48, label: 'O', att: 0.65, note: 'C5 ether tether' },
        { id: 15, x: 124, y: 34, label: '', att: 0.44 },
        { id: 16, x: 150, y: 48, label: '', att: 0.40 },
        { id: 17, x: 178, y: 34, label: '', att: 0.36 },
        { id: 18, x: 204, y: 48, label: '', att: 0.30 },
        { id: 19, x: 232, y: 34, label: '', att: 0.28 },
        { id: 20, x: 258, y: 48, label: '', att: 0.25 },
        { id: 21, x: 286, y: 34, label: '', att: 0.22 },
        { id: 22, x: 312, y: 48, label: '', att: 0.20 }
      ],
      bonds: [
        [0, 1, 2], [1, 3, 1], [3, 4, 2], [4, 2, 1], [2, 0, 1],
        [3, 5, 1], [5, 6, 2], [6, 7, 1], [7, 8, 2], [8, 4, 1],
        [6, 9, 1], [9, 10, 2], [10, 11, 1], [11, 12, 1], [12, 7, 1], [11, 13, 2],
        [5, 14, 1], [14, 15, 1], [15, 16, 1], [16, 17, 2], [17, 18, 1], [18, 19, 1], [19, 20, 1], [20, 21, 2], [21, 22, 1]
      ]
    },

    phylloquinone: {
      name: 'Phylloquinone (Vitamin K₁)',
      formula: 'C₃₁H₄₆O₂',
      roleLabel: 'FOOD BIOACTIVE • SPINACH COFACTOR (~483 µg/100g)',
      atoms: [
        // Naphthoquinone Ring A (0-5)
        { id: 0, x: 64, y: 78, label: '', att: 0.48 },
        { id: 1, x: 90, y: 93, label: '', att: 0.72 },
        { id: 2, x: 90, y: 123, label: '', att: 0.72 },
        { id: 3, x: 64, y: 138, label: '', att: 0.48 },
        { id: 4, x: 38, y: 123, label: '', att: 0.36 },
        { id: 5, x: 38, y: 93, label: '', att: 0.36 },
        // Quinone Ring B (6-9)
        { id: 6, x: 116, y: 78, label: '', att: 0.94, note: 'C1 Quinone redox carbon' },
        { id: 7, x: 142, y: 93, label: '', att: 0.80 },
        { id: 8, x: 142, y: 123, label: '', att: 0.82 },
        { id: 9, x: 116, y: 138, label: '', att: 0.94, note: 'C4 Quinone redox carbon' },
        // Quinone Oxygens + C2 Methyl (10-12)
        { id: 10, x: 116, y: 48, label: 'O', att: 0.97, note: '1,4-Naphthoquinone carbonyl — directly reduced by VKORC1 / NQO1' },
        { id: 11, x: 168, y: 78, label: '', att: 0.56 },
        { id: 12, x: 116, y: 168, label: 'O', att: 0.97, note: 'Quinone oxygen competing directly against Warfarin blockade' },
        // Phytyl isoprenoid tail (13-19)
        { id: 13, x: 170, y: 138, label: '', att: 0.46 },
        { id: 14, x: 196, y: 123, label: '', att: 0.36 },
        { id: 15, x: 224, y: 138, label: '', att: 0.30 },
        { id: 16, x: 250, y: 123, label: '', att: 0.25 },
        { id: 17, x: 250, y: 93, label: '', att: 0.20 },
        { id: 18, x: 278, y: 138, label: '', att: 0.20 },
        { id: 19, x: 306, y: 123, label: '', att: 0.18 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 2], [2, 3, 1], [3, 4, 2], [4, 5, 1], [5, 0, 2],
        [1, 6, 1], [6, 7, 1], [7, 8, 2], [8, 9, 1], [9, 2, 1],
        [6, 10, 2], [7, 11, 1], [9, 12, 2],
        [8, 13, 1], [13, 14, 1], [14, 15, 2], [15, 16, 1], [16, 17, 1], [16, 18, 1], [18, 19, 1]
      ]
    },

    calcium_chelate: {
      name: 'Divalent Calcium Complex (Ca²⁺)',
      formula: 'Ca²⁺ • [Casein/Lactate]₂',
      roleLabel: 'FOOD NUTRIENT • DAIRY LUMINAL CHELATOR',
      atoms: [
        { id: 0, x: 170, y: 108, label: 'Ca²⁺', att: 0.98, note: 'Divalent calcium cation (~120mg/100mL) forming insoluble GI chelate' },
        { id: 1, x: 112, y: 84, label: 'O⁻', att: 0.88, note: 'Lactate / phosphoserine oxygen donor' },
        { id: 2, x: 112, y: 132, label: 'O', att: 0.84 },
        { id: 3, x: 82, y: 108, label: '', att: 0.56 },
        { id: 4, x: 48, y: 108, label: '', att: 0.34 },
        { id: 5, x: 228, y: 84, label: 'O⁻', att: 0.88, note: 'Exchangeable ligand site seized by drug 4-oxo / 3-carboxyl' },
        { id: 6, x: 228, y: 132, label: 'O', att: 0.84 },
        { id: 7, x: 258, y: 108, label: '', att: 0.56 },
        { id: 8, x: 292, y: 108, label: '', att: 0.34 }
      ],
      bonds: [
        [0, 1, 3], [0, 2, 3], [1, 3, 1], [2, 3, 2], [3, 4, 1],
        [0, 5, 3], [0, 6, 3], [5, 7, 1], [6, 7, 2], [7, 8, 1]
      ]
    },

    quercetin: {
      name: 'Quercetin Glycoside (Flavonol)',
      formula: 'C₁₅H₁₀O₇',
      roleLabel: 'FOOD BIOACTIVE • GALA APPLE POLYPHENOL',
      atoms: [
        // A-ring (0-5)
        { id: 0, x: 64, y: 84, label: '', att: 0.22 },
        { id: 1, x: 90, y: 99, label: '', att: 0.24 },
        { id: 2, x: 90, y: 129, label: '', att: 0.24 },
        { id: 3, x: 64, y: 144, label: '', att: 0.20 },
        { id: 4, x: 38, y: 129, label: '', att: 0.18 },
        { id: 5, x: 38, y: 99, label: '', att: 0.18 },
        { id: 6, x: 64, y: 54, label: 'OH', att: 0.26, note: 'Antioxidant phenolic hydroxyl (no CYP3A4 / VKORC1 inhibition)' },
        { id: 7, x: 14, y: 144, label: 'HO', att: 0.24 },
        // C-ring Benzopyrone (8-11)
        { id: 8, x: 116, y: 84, label: '', att: 0.28 },
        { id: 9, x: 142, y: 99, label: '', att: 0.28 },
        { id: 10, x: 142, y: 129, label: '', att: 0.26 },
        { id: 11, x: 116, y: 144, label: 'O', att: 0.24 },
        { id: 12, x: 116, y: 54, label: 'O', att: 0.28 },
        { id: 13, x: 168, y: 84, label: 'OH', att: 0.26 },
        // B-ring Catechol (14-21)
        { id: 14, x: 170, y: 144, label: '', att: 0.24 },
        { id: 15, x: 196, y: 129, label: '', att: 0.22 },
        { id: 16, x: 222, y: 144, label: '', att: 0.24 },
        { id: 17, x: 222, y: 174, label: '', att: 0.24 },
        { id: 18, x: 196, y: 189, label: '', att: 0.22 },
        { id: 19, x: 170, y: 174, label: '', att: 0.20 },
        { id: 20, x: 248, y: 129, label: 'OH', att: 0.28, note: 'Benign dietary radical-scavenging catechol' },
        { id: 21, x: 248, y: 189, label: 'OH', att: 0.28 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 2], [2, 3, 1], [3, 4, 2], [4, 5, 1], [5, 0, 2],
        [0, 6, 1], [4, 7, 1],
        [1, 8, 1], [8, 9, 1], [9, 10, 2], [10, 11, 1], [11, 2, 1],
        [8, 12, 2], [9, 13, 1],
        [10, 14, 1], [14, 15, 2], [15, 16, 1], [16, 17, 2], [17, 18, 1], [18, 19, 2], [19, 14, 1],
        [16, 20, 1], [17, 21, 1]
      ]
    },

    ascorbic_acid: {
      name: 'Ascorbic Acid (Vitamin C)',
      formula: 'C₆H₈O₆',
      roleLabel: 'FOOD BIOACTIVE • SWEET NAVEL ORANGE ANTIOXIDANT',
      atoms: [
        // 5-ring Furanone lactone (0-4)
        { id: 0, x: 112, y: 94, label: '', att: 0.88, note: 'C2 Enediol carbon' },
        { id: 1, x: 146, y: 94, label: '', att: 0.90, note: 'C3 Enediol electron-donor carbon' },
        { id: 2, x: 158, y: 126, label: '', att: 0.60 },
        { id: 3, x: 129, y: 146, label: 'O', att: 0.56 },
        { id: 4, x: 100, y: 126, label: '', att: 0.64 },
        // Enediol OH + Carbonyl (5-7)
        { id: 5, x: 96, y: 66, label: 'HO', att: 0.94, note: 'C2 Enediol hydroxyl — redox & radical-scavenging donor' },
        { id: 6, x: 162, y: 66, label: 'OH', att: 0.95, note: 'C3 Enediol hydroxyl (pKa 4.2) — active redox & antioxidant group' },
        { id: 7, x: 68, y: 138, label: 'O', att: 0.62 },
        // Dihydroxyethyl side chain (8-11)
        { id: 8, x: 192, y: 126, label: '', att: 0.44 },
        { id: 9, x: 206, y: 156, label: 'OH', att: 0.48 },
        { id: 10, x: 222, y: 110, label: '', att: 0.34 },
        { id: 11, x: 252, y: 126, label: 'OH', att: 0.36 }
      ],
      bonds: [
        [0, 1, 2], [1, 2, 1], [2, 3, 1], [3, 4, 1], [4, 0, 1],
        [0, 5, 1], [1, 6, 1], [4, 7, 2],
        [2, 8, 1], [8, 9, 1], [8, 10, 1], [10, 11, 1]
      ]
    },

    caffeine: {
      name: 'Caffeine (Methylxanthine)',
      formula: 'C₈H₁₀N₄O₂',
      roleLabel: 'FOOD BIOACTIVE • COFFEE ALKALOID MATRIX',
      atoms: [
        // Pyrimidinedione 6-ring (0-5)
        { id: 0, x: 102, y: 78, label: 'N', att: 0.52 },
        { id: 1, x: 130, y: 64, label: '', att: 0.64 },
        { id: 2, x: 158, y: 78, label: '', att: 0.56 },
        { id: 3, x: 158, y: 110, label: '', att: 0.54 },
        { id: 4, x: 130, y: 126, label: 'N', att: 0.52 },
        { id: 5, x: 102, y: 110, label: '', att: 0.64 },
        // Carbonyls & N-methyls (6-9)
        { id: 6, x: 130, y: 34, label: 'O', att: 0.68, note: 'C6 Xanthine carbonyl' },
        { id: 7, x: 74, y: 126, label: 'O', att: 0.68, note: 'C2 Xanthine carbonyl' },
        { id: 8, x: 76, y: 62, label: 'H₃C', att: 0.32 },
        { id: 9, x: 130, y: 158, label: 'CH₃', att: 0.32 },
        // Fused Imidazole 5-ring (10-12)
        { id: 10, x: 188, y: 68, label: 'N', att: 0.58, note: 'N7 Methylimidazole nitrogen' },
        { id: 11, x: 206, y: 94, label: '', att: 0.46 },
        { id: 12, x: 188, y: 120, label: 'N', att: 0.56 },
        { id: 13, x: 202, y: 38, label: 'CH₃', att: 0.34 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 1], [2, 3, 2], [3, 4, 1], [4, 5, 1], [5, 0, 1],
        [1, 6, 2], [5, 7, 2], [0, 8, 1], [4, 9, 1],
        [2, 10, 1], [10, 11, 1], [11, 12, 2], [12, 3, 1], [10, 13, 1]
      ]
    },

    ethanol: {
      name: 'Ethanol',
      formula: 'C₂H₅OH',
      roleLabel: 'FOOD BIOACTIVE • ALCOHOL HEPATIC SUBSTRATE',
      atoms: [
        { id: 0, x: 98, y: 122, label: 'H₃C', att: 0.42 },
        { id: 1, x: 158, y: 90, label: 'CH₂', att: 0.78, note: 'α-Carbon oxidized by ADH to acetaldehyde' },
        { id: 2, x: 218, y: 122, label: 'OH', att: 0.94, note: 'Hydroxyl group generating NADH excess & impairing lactate clearance' }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 1]
      ]
    },

    tyramine: {
      name: 'Tyramine',
      formula: 'C₈H₁₁NO',
      roleLabel: 'FOOD BIOACTIVE • AGED CHEESE VASOPRESSOR AMINE',
      atoms: [
        { id: 0, x: 56, y: 108, label: 'HO', att: 0.54 },
        { id: 1, x: 92, y: 108, label: '', att: 0.48 },
        { id: 2, x: 110, y: 78, label: '', att: 0.44 },
        { id: 3, x: 146, y: 78, label: '', att: 0.48 },
        { id: 4, x: 164, y: 108, label: '', att: 0.56 },
        { id: 5, x: 146, y: 138, label: '', att: 0.48 },
        { id: 6, x: 110, y: 138, label: '', att: 0.44 },
        { id: 7, x: 200, y: 108, label: '', att: 0.74 },
        { id: 8, x: 230, y: 88, label: '', att: 0.84 },
        { id: 9, x: 266, y: 108, label: 'NH₂', att: 0.96, note: 'Primary ethylamine — MAO-A catabolism target' }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 2], [2, 3, 1], [3, 4, 2], [4, 5, 1], [5, 6, 2], [6, 1, 1],
        [4, 7, 1], [7, 8, 1], [8, 9, 1]
      ]
    },

    beta_glucan: {
      name: 'β-Glucan Pyranose Unit',
      formula: '(C₆H₁₀O₅)ₙ',
      roleLabel: 'FOOD MATRIX • OATMEAL SOLUBLE FIBER',
      atoms: [
        { id: 0, x: 120, y: 84, label: '', att: 0.42 },
        { id: 1, x: 156, y: 72, label: 'O', att: 0.48 },
        { id: 2, x: 190, y: 92, label: '', att: 0.50 },
        { id: 3, x: 190, y: 128, label: '', att: 0.52 },
        { id: 4, x: 154, y: 146, label: '', att: 0.54 },
        { id: 5, x: 120, y: 124, label: '', att: 0.48 },
        { id: 6, x: 92, y: 66, label: 'HO', att: 0.52, note: 'C6 Hydrophilic hydroxyl — mild luminal viscosity matrix' },
        { id: 7, x: 224, y: 74, label: 'O—', att: 0.44 },
        { id: 8, x: 224, y: 148, label: 'OH', att: 0.54 },
        { id: 9, x: 154, y: 178, label: 'OH', att: 0.54 },
        { id: 10, x: 86, y: 140, label: '—O', att: 0.44 }
      ],
      bonds: [
        [0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1], [4, 5, 1], [5, 0, 1],
        [0, 6, 1], [2, 7, 1], [3, 8, 1], [4, 9, 1], [5, 10, 1]
      ]
    },

    potassium_citrate: {
      name: 'Potassium Citrate Complex',
      formula: 'K⁺ • C₆H₅O₇³⁻',
      roleLabel: 'FOOD NUTRIENT • HIGH-POTASSIUM ELECTROLYTE',
      atoms: [
        { id: 0, x: 64, y: 108, label: 'K⁺', att: 0.94, note: 'Free dietary potassium cation (~358mg/100g)' },
        { id: 1, x: 136, y: 108, label: 'O⁻', att: 0.82 },
        { id: 2, x: 168, y: 108, label: '', att: 0.56 },
        { id: 3, x: 168, y: 74, label: 'O', att: 0.62 },
        { id: 4, x: 204, y: 108, label: '', att: 0.44 },
        { id: 5, x: 238, y: 108, label: '', att: 0.52 },
        { id: 6, x: 238, y: 74, label: 'OH', att: 0.56 },
        { id: 7, x: 274, y: 108, label: '', att: 0.44 },
        { id: 8, x: 304, y: 108, label: 'COO⁻', att: 0.66 }
      ],
      bonds: [
        [0, 1, 3], [1, 2, 1], [2, 3, 2], [2, 4, 1], [4, 5, 1], [5, 6, 1], [5, 7, 1], [7, 8, 1]
      ]
    }
  };

  /* ------------------------------------------------------------------------
     2. Curated Pharmacology Database (Drug Profiles, Food Profiles, Exact Pairs)
     ------------------------------------------------------------------------ */
  const DRUG_PROFILES = {
    atorvastatin: {
      display: 'Atorvastatin',
      class: 'statin_cyp3a4',
      moleculeKey: 'atorvastatin',
      imprint: 'ATV 20 • White Elliptical Film-Coated Tablet (97.2% conf.)',
      defaultAlts: [
        { name: 'Sweet Navel Oranges', bioactive: 'Ascorbate • 0 Furanocoumarins', reason: 'Lacks bergamottin and 6\',7\'-dihydroxybergamottin; preserves normal CYP3A4 first-pass clearance.' },
        { name: 'Gala Apples', bioactive: 'Quercetin / Pectin • AUC 1.01x', reason: 'Zero CYP3A4 or OATP1B1 inhibition; dietary soluble pectin supports lipid wellness.' },
        { name: 'Blueberries', bioactive: 'Anthocyanins • Safe Matrix', reason: 'Polyphenol profile does not alter intestinal CYP3A4 catalytic activity.' },
        { name: 'Rolled Oats', bioactive: 'β-Glucan • Non-Inhibitory', reason: 'Gentle soluble fiber compatible with evening or morning statin dosing.' }
      ]
    },
    simvastatin: {
      display: 'Simvastatin',
      class: 'statin_cyp3a4',
      moleculeKey: 'atorvastatin',
      imprint: 'SIM 40 • Brick-Red Oval Tablet (95.8% conf.)',
      defaultAlts: [
        { name: 'Sweet Navel Oranges', bioactive: 'Ascorbate • 0 Furanocoumarins', reason: 'Sweet orange cultivars lack furanocoumarin suicide inhibitors.' },
        { name: 'Gala Apples', bioactive: 'Quercetin • CYP3A4 Neutral', reason: 'Safe daily fruit option without elevating simvastatin acid exposure.' },
        { name: 'Strawberries', bioactive: 'Ellagic Acid • Safe', reason: 'No effect on intestinal CYP3A4 metabolism.' },
        { name: 'Steamed Carrots', bioactive: 'β-Carotene • Safe', reason: 'Inert nutritional profile with full statin predictability.' }
      ]
    },
    warfarin: {
      display: 'Warfarin',
      class: 'vka_anticoagulant',
      moleculeKey: 'warfarin',
      imprint: 'WAR 5 • Peach Scored Round Tablet (98.1% conf.)',
      defaultAlts: [
        { name: 'Gala Apples', bioactive: 'Vit K₁ < 2.2 µg/100g', reason: 'Negligible phylloquinone keeps VKORC1 inhibition and therapeutic INR rock-steady.' },
        { name: 'Sweet Navel Oranges', bioactive: 'Vit K₁ < 0.1 µg/100g', reason: 'Virtually zero Vitamin K₁; ideal citrus choice without Coumadin antagonism.' },
        { name: 'Peeled Cucumber', bioactive: 'Vit K₁ ~ 7 µg/100g', reason: 'Removing dark green skin eliminates ~75% of phylloquinone content.' },
        { name: 'Ripe Bananas', bioactive: 'Vit K₁ ~ 0.5 µg/100g', reason: 'Zero clotting-factor antagonism; safe consistent snack.' }
      ]
    },
    ciprofloxacin: {
      display: 'Ciprofloxacin',
      class: 'fluoroquinolone',
      moleculeKey: 'ciprofloxacin',
      imprint: 'CIP 500 • White Capsule-Shaped Tablet (96.9% conf.)',
      defaultAlts: [
        { name: 'Gala Apples', bioactive: 'Ca²⁺ < 6 mg/100g', reason: 'Minimal divalent cations prevent insoluble β-keto acid chelation in the GI tract.' },
        { name: 'Sweet Navel Oranges', bioactive: 'Non-Fortified • Ca²⁺ Low', reason: 'Unfortified whole oranges preserve 70–80% fluoroquinolone bioavailability.' },
        { name: 'Steamed White Rice', bioactive: 'Low-Cation Starch', reason: 'Clean carbohydrate matrix buffers stomach gently without chelating Ca²⁺/Mg²⁺.' },
        { name: 'Chamomile Herbal Tea', bioactive: 'Ca²⁺ Trace • Hydrating', reason: 'Supports renal fluoroquinolone clearance with zero multivalent cation binding.' }
      ]
    },
    ferrous_sulfate: {
      display: 'Ferrous Sulfate',
      class: 'iron_supplement',
      moleculeKey: 'ferrous_sulfate',
      imprint: 'FE 325 • Emerald Coated Round Tablet (95.4% conf.)',
      defaultAlts: [
        { name: 'Sweet Navel Oranges', bioactive: 'Vitamin C ~ 53 mg/100g', reason: 'Ascorbate reduces Fe³⁺ → Fe²⁺ and keeps iron soluble for peak DMT1 absorption.' },
        { name: 'Fresh Strawberries', bioactive: 'Ascorbic + Citric Acid', reason: 'Synergistic organic acids significantly enhance duodenal non-heme iron uptake.' },
        { name: 'Red Bell Peppers', bioactive: 'Vitamin C ~ 128 mg/100g', reason: 'Potent non-citrus ascorbate booster without phytate or tannin interference.' },
        { id: 'gala', name: 'Gala Apples', bioactive: 'Low Phytate • Safe', reason: 'Gentle on GI mucosa without polyphenol-tannin iron precipitation.' }
      ]
    },
    ibuprofen: {
      display: 'Ibuprofen',
      class: 'nsaid',
      moleculeKey: 'ibuprofen',
      imprint: 'IBU 200 • Coated Brown Caplet (96.0% conf.)',
      defaultAlts: [
        { name: 'Sweet Navel Oranges', bioactive: 'Gentle Buffering Matrix', reason: 'Light natural sugars and hydration cushion gastric mucosa alongside COX-1 inhibition.' },
        { name: 'Gala Apples', bioactive: 'Pectin Fiber • Safe', reason: 'Mild pectin slows gastric acid irritation without blunting analgesic efficacy.' },
        { name: 'Plain Oatmeal', bioactive: 'β-Glucan Buffer', reason: 'Coats stomach lining cleanly; prevents NSAID dyspepsia with normal AUC.' },
        { name: 'Ripe Bananas', bioactive: 'Mucoprotective Matrix', reason: 'Natural banana pectin provides comforting gastric buffering.' }
      ]
    },
    metformin: {
      display: 'Metformin',
      class: 'biguanide',
      moleculeKey: 'metformin',
      imprint: 'MET 500 • White Round Film Tablet (97.5% conf.)',
      defaultAlts: [
        { name: 'Gala Apples', bioactive: 'Low-GI Polyphenols', reason: 'Steady glycemic fiber complements AMPK activation with zero lactic acidosis risk.' },
        { name: 'Sweet Navel Oranges', bioactive: 'Whole Citrus Fiber', reason: 'Safe glycemic profile without ethanol-driven lactate accumulation.' },
        { name: 'Unsweetened Almond Milk', bioactive: 'Zero Ethanol • Low Carb', reason: 'Hydrating dairy alternative safe for twice-daily metformin regimens.' },
        { name: 'Steamed Broccoli', bioactive: 'Sulforaphane • Safe', reason: 'Synergistic metabolic support without hepatic NADH stress.' }
      ]
    },
    levothyroxine: {
      display: 'Levothyroxine',
      class: 'thyroid',
      moleculeKey: 'levothyroxine',
      imprint: 'SYN 50 • White Scored Tablet (96.2% conf.)',
      defaultAlts: [
        { name: 'Plain Water (Fasted)', bioactive: 'pH 7.0 • Optimal Uptake', reason: 'Taking T₄ with 240 mL water 45–60 min pre-meal yields maximum bioavailability.' },
        { name: 'Gala Apples (Spaced 1h)', bioactive: 'Low Ca²⁺ / Zero Soy', reason: 'Once T₄ clears the duodenum, apples introduce zero isoflavone or calcium binding.' },
        { name: 'Sweet Navel Oranges (Spaced 1h)', bioactive: 'Acidic C • Unfortified', reason: 'Mild gastric acidity after spacing poses zero T₄ sequestration.' },
        { name: 'White Rice Toast (Spaced 1h)', bioactive: 'Low-Fiber Starch', reason: 'Avoids bran-mediated T₄ entrapment in the small bowel.' }
      ]
    },
    lisinopril: {
      display: 'Lisinopril',
      class: 'ace_inhibitor',
      moleculeKey: 'lisinopril',
      imprint: 'LIS 10 • Pink Round Tablet (95.1% conf.)',
      defaultAlts: [
        { name: 'Gala Apples', bioactive: 'Low K⁺ (~107 mg/100g)', reason: 'Safe low-potassium fruit preventing aldosterone-suppressed hyperkalemia.' },
        { name: 'Blueberries', bioactive: 'Very Low K⁺ (~77 mg/100g)', reason: 'Antioxidant endothelial support with minimal renal potassium burden.' },
        { name: 'Sweet Navel Oranges', bioactive: 'Moderate K⁺ (1 serving)', reason: 'One whole orange provides controlled potassium without KCl spike.' },
        { name: 'Peeled Cucumber', bioactive: 'Low K⁺ • Hydrating', reason: 'Zero risk of serum potassium elevation during ACE therapy.' }
      ]
    },
    amoxicillin: {
      display: 'Amoxicillin',
      class: 'beta_lactam',
      moleculeKey: 'amoxicillin',
      imprint: 'AMX 500 • Pink/Blue Capsule (96.4% conf.)',
      defaultAlts: [
        { name: 'Gala Apples', bioactive: 'Gentle Pectin Matrix', reason: 'Well-tolerated alongside amoxicillin without affecting PEPT1 absorption.' },
        { name: 'Plain Yogurt (Live)', bioactive: 'Probiotic Support', reason: 'Beta-lactams do not chelate Ca²⁺; live cultures protect gut microbiome balance.' },
        { name: 'Sweet Navel Oranges', bioactive: 'Vitamin C • Safe', reason: 'Compatible citrus hydration during antibiotic course.' },
        { name: 'Rolled Oats', bioactive: 'Prebiotic Fiber', reason: 'Supports commensal gut flora during therapy with full bioavailability.' }
      ]
    }
  };

  const FOOD_PROFILES = {
    grapefruit: {
      display: 'Grapefruit Juice',
      category: 'furanocoumarin',
      moleculeKey: 'bergamottin'
    },
    spinach: {
      display: 'Spinach',
      category: 'high_vit_k',
      moleculeKey: 'phylloquinone'
    },
    milk: {
      display: 'Whole Milk',
      category: 'high_calcium',
      moleculeKey: 'calcium_chelate'
    },
    coffee: {
      display: 'Coffee',
      category: 'caffeine_polyphenol',
      moleculeKey: 'caffeine'
    },
    gala_apples: {
      display: 'Gala Apples',
      category: 'safe_fruit',
      moleculeKey: 'quercetin'
    },
    sweet_oranges: {
      display: 'Sweet Navel Oranges',
      category: 'citrus_sweet',
      moleculeKey: 'ascorbic_acid'
    },
    oatmeal: {
      display: 'Oatmeal',
      category: 'soluble_fiber',
      moleculeKey: 'beta_glucan'
    },
    avocado: {
      display: 'Avocado',
      category: 'moderate_vit_k',
      moleculeKey: 'phylloquinone'
    },
    bananas: {
      display: 'Bananas',
      category: 'high_potassium',
      moleculeKey: 'potassium_citrate'
    },
    alcohol: {
      display: 'Red Wine / Alcohol',
      category: 'alcohol',
      moleculeKey: 'ethanol'
    },
    aged_cheese: {
      display: 'Aged Cheddar',
      category: 'tyramine',
      moleculeKey: 'tyramine'
    }
  };

  /* Exact Clinical Pair Overrides for Maximum Precision */
  const CURATED_PAIRS = {
    'atorvastatin|grapefruit': {
      risk: 'unsafe',
      verdict: 'Contraindicated — Avoid Co-Ingestion',
      aucShift: '+280% AUC',
      severity: 'HIGH / MAJOR',
      confidence: '98.4%',
      bridgeLabel: 'CYP3A4 Irreversible Inactivation',
      pathways: ['CYP3A4 Suicide Inhibition', 'Intestinal First-Pass Blockade', 'Myotoxicity Risk'],
      summary: 'Furanocoumarins in grapefruit juice (primarily bergamottin and 6\',7\'-dihydroxybergamottin) undergo CYP3A4-mediated furan epoxidation to form a covalent adduct that permanently destroys intestinal CYP3A4 enterocyte enzymes. Because atorvastatin relies heavily on intestinal CYP3A4 first-pass metabolism, systemic plasma exposure surges 2.5–3.8×, elevating risk of skeletal myopathy and rhabdomyolysis.',
      guidance: 'Clinical Action: Avoid grapefruit and pomelo products completely during atorvastatin therapy. Substitution with sweet navel oranges or Gala apples eliminates CYP3A4 inactivation.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'simvastatin|grapefruit': {
      risk: 'unsafe',
      verdict: 'Strictly Contraindicated',
      aucShift: '+420% AUC',
      severity: 'CRITICAL',
      confidence: '99.1%',
      bridgeLabel: 'CYP3A4 Lactone Surge',
      pathways: ['CYP3A4 Mechanism-Based Inhibition', 'Lactone Prodrug Accumulation', 'Rhabdomyolysis'],
      summary: 'Simvastatin lactone undergoes extensive gut-wall CYP3A4 extraction (>85% first-pass loss). Bergamottin from grapefruit juice irreversibly inactivates intestinal CYP3A4 for 24–72 hours, multiplying systemic simvastatin AUC by 4–7× and creating acute risk of severe myopathy or renal injury.',
      guidance: 'Clinical Action: Eliminate grapefruit juice entirely while taking simvastatin, or switch to a non-CYP3A4 statin under clinician supervision.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'warfarin|spinach': {
      risk: 'unsafe',
      verdict: 'Major Antagonism — INR Drop Risk',
      aucShift: '-45% INR',
      severity: 'HIGH / MAJOR',
      confidence: '97.6%',
      bridgeLabel: 'VKORC1 Cofactor Bypass',
      pathways: ['VKORC1 Direct Antagonism', 'Factor II/VII/IX/X Synthesis', 'Thrombotic Risk'],
      summary: 'Raw and cooked spinach deliver high concentrations of phylloquinone (Vitamin K₁, ~483 µg/100g). This exogenous Vitamin K₁ floods hepatic Vitamin K epoxide reductase (VKORC1) and alternative DT-diaphorase pathways, bypassing warfarin\'s 4-hydroxycoumarin blockade and rapidly restoring active clotting factors II, VII, IX, and X—lowering INR and increasing clot risk.',
      guidance: 'Clinical Action: Avoid sudden large servings of spinach or leafy greens. Keep dietary Vitamin K intake low and strictly consistent, or substitute Gala apples and sweet navel oranges.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'ciprofloxacin|milk': {
      risk: 'unsafe',
      verdict: 'Avoid Simultaneous Intake',
      aucShift: '-42% F',
      severity: 'HIGH / MAJOR',
      confidence: '98.0%',
      bridgeLabel: 'Bidentate Ca²⁺ Chelation',
      pathways: ['Divalent Cation Chelation', 'β-Keto Acid Complexation', 'Treatment Failure Risk'],
      summary: 'Whole milk supplies ~120 mg/100 mL of divalent calcium (Ca²⁺) alongside casein phosphopeptides. In the upper GI tract, Ca²⁺ coordinates tightly between the 4-oxo carbonyl and 3-carboxylic acid oxygens of ciprofloxacin, forming a bulky, poorly soluble 1:2 chelate complex that cannot cross intestinal epithelia—cutting oral bioavailability by 30–50%.',
      guidance: 'Clinical Action: Separate ciprofloxacin from milk, yogurt, and calcium-fortified foods by at least 2 hours before or 4–6 hours after the dose.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'ferrous_sulfate|sweet_oranges': {
      risk: 'safe',
      verdict: 'Synergistic Safe Co-Administration',
      aucShift: '+210% Fe²⁺',
      severity: 'BENEFICIAL',
      confidence: '97.8%',
      bridgeLabel: 'Fe³⁺ → Fe²⁺ Ascorbate Reduction',
      pathways: ['Ascorbate Redox Reduction', 'DMT1 Transporter Synergy', 'Soluble Chelate Formation'],
      summary: 'Sweet navel oranges provide natural ascorbic acid (~53 mg/100g) and mild citric acid. The enediol group of ascorbic acid rapidly reduces poorly soluble ferric iron (Fe³⁺) to soluble ferrous iron (Fe²⁺) and forms a low-molecular-weight chelate that remains stable across rising duodenal pH, boosting non-heme iron uptake via DMT1 transporters by 2–3×.',
      guidance: 'Clinical Action: Safe and clinically recommended. Taking ferrous sulfate alongside fresh sweet navel oranges optimizes iron absorption.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'warfarin|gala_apples': {
      risk: 'safe',
      verdict: 'Safe Dietary Pairing',
      aucShift: '1.00x INR',
      severity: 'COMPATIBLE',
      confidence: '98.2%',
      bridgeLabel: 'Zero VKORC1 Interference',
      pathways: ['Negligible Phylloquinone (<2.2 µg)', 'Preserved Coumarin Blockade', 'Vascular Polyphenols'],
      summary: 'Gala apples contain negligible Vitamin K₁ (<2.2 µg/100g) and non-inhibitory levels of quercetin glycosides. Neither intestinal absorption nor hepatic CYP2C9 clearance of warfarin is perturbed, allowing VKORC1 anticoagulation and INR targets (2.0–3.0) to remain completely stable.',
      guidance: 'Clinical Action: Safe for unrestricted daily consumption with warfarin therapy.',
      drugAttScale: 0.35,
      foodAttScale: 0.35
    },
    'warfarin|sweet_oranges': {
      risk: 'safe',
      verdict: 'Safe Dietary Pairing',
      aucShift: '1.00x INR',
      severity: 'COMPATIBLE',
      confidence: '97.9%',
      bridgeLabel: 'Inert Citrus Profile',
      pathways: ['Zero Vitamin K₁', 'CYP2C9 Preserved', 'Normal Platelet Function'],
      summary: 'Sweet navel oranges contain virtually zero phylloquinone (<0.1 µg/100g) and lack the furanocoumarins found in grapefruit. Co-ingestion preserves steady S-warfarin CYP2C9 clearance and predictable prothrombin times.',
      guidance: 'Clinical Action: Safe citrus option during anticoagulant therapy.',
      drugAttScale: 0.32,
      foodAttScale: 0.32
    },
    'atorvastatin|gala_apples': {
      risk: 'safe',
      verdict: 'Safe & Heart-Healthy Pairing',
      aucShift: '1.01x AUC',
      severity: 'COMPATIBLE',
      confidence: '98.5%',
      bridgeLabel: 'CYP3A4 Fully Preserved',
      pathways: ['Zero Furanocoumarins', 'Intact CYP3A4 Metabolism', 'Soluble Pectin Synergy'],
      summary: 'Gala apples are completely devoid of CYP3A4 suicide-inhibiting furanocoumarins. Apple polyphenols (quercetin glycosides) and pectin support endothelial health without raising systemic atorvastatin exposure or impairing OATP1B1 hepatic uptake.',
      guidance: 'Clinical Action: Safe to consume freely at any time relative to your atorvastatin dose.',
      drugAttScale: 0.35,
      foodAttScale: 0.32
    },
    'atorvastatin|sweet_oranges': {
      risk: 'safe',
      verdict: 'Safe Citrus Alternative',
      aucShift: '1.02x AUC',
      severity: 'COMPATIBLE',
      confidence: '98.0%',
      bridgeLabel: 'No Bergamottin Warhead',
      pathways: ['Furanocoumarin-Free Citrus', 'Normal First-Pass Extraction', 'Antioxidant Vitamin C'],
      summary: 'Unlike grapefruit, pomelo, or Seville bitter oranges, sweet navel oranges do not synthesize bergamottin or 6\',7\'-dihydroxybergamottin. Intestinal CYP3A4 catalytic turnover of atorvastatin continues undisturbed with bioequivalent systemic exposure.',
      guidance: 'Clinical Action: Safe citrus swap for patients taking CYP3A4-metabolized statins.',
      drugAttScale: 0.35,
      foodAttScale: 0.32
    },
    'ciprofloxacin|gala_apples': {
      risk: 'safe',
      verdict: 'Safe Co-Administration',
      aucShift: '0.98x F',
      severity: 'COMPATIBLE',
      confidence: '97.4%',
      bridgeLabel: 'No Divalent Chelation',
      pathways: ['Ultra-Low Ca²⁺ (<6 mg)', 'Free β-Keto Acid Pharmacophore', 'Full Bactericidal Cmax'],
      summary: 'Gala apples contain minimal calcium (<6 mg/100g) and magnesium, avoiding divalent cation coordination at ciprofloxacin\'s 3-carboxyl / 4-oxo binding pocket. Oral bioavailability remains unimpaired (~75–80%) for effective antimicrobial Cmax/MIC.',
      guidance: 'Clinical Action: Safe fruit snack before or after taking ciprofloxacin.',
      drugAttScale: 0.36,
      foodAttScale: 0.32
    },
    'ibuprofen|coffee': {
      risk: 'neutral',
      verdict: 'Neutral — Minor Absorption Shift',
      aucShift: '1.04x AUC',
      severity: 'NON-SIGNIFICANT',
      confidence: '94.8%',
      bridgeLabel: 'Mild Gastric Tmax Shift',
      pathways: ['Unchanged CYP2C9 Clearance', 'Slightly Faster Tmax (-12 min)', 'Mild GI Acidity Note'],
      summary: 'Caffeine mildly accelerates gastric emptying and stimulates transient gastric acid secretion, slightly advancing ibuprofen peak plasma time (Tmax) without altering hepatic CYP2C9 oxidation or total systemic AUC (1.04×). In fact, low-dose caffeine is occasionally co-formulated for tension headache synergy.',
      guidance: 'Clinical Action: Generally non-significant and safe in healthy adults; avoid on an empty stomach if prone to acid reflux.',
      drugAttScale: 0.68,
      foodAttScale: 0.68
    },
    'atorvastatin|oatmeal': {
      risk: 'neutral',
      verdict: 'Neutral — Clinically Bioequivalent',
      aucShift: '0.93x AUC',
      severity: 'NON-SIGNIFICANT',
      confidence: '95.2%',
      bridgeLabel: 'Minor Luminal Fiber Delay',
      pathways: ['β-Glucan Viscosity', 'Minor Cmax Attenuation (-10%)', 'CYP3A4 Unchanged'],
      summary: 'Oat β-glucan soluble fiber increases intestinal lumen viscosity and transiently binds bile micelles, modestly delaying atorvastatin Tmax by ~20 minutes and reducing Cmax by ~10%. Total 24-hour AUC and LDL-lowering pharmacodynamic response remain >92% bioequivalent.',
      guidance: 'Clinical Action: No avoidance or dose adjustment necessary; consistent daily timing is sufficient.',
      drugAttScale: 0.62,
      foodAttScale: 0.66
    },
    'metformin|coffee': {
      risk: 'neutral',
      verdict: 'Neutral — Non-Significant Shift',
      aucShift: '0.96x AUC',
      severity: 'NON-SIGNIFICANT',
      confidence: '94.3%',
      bridgeLabel: 'Minimal OCT1 Competition',
      pathways: ['Trace Chlorogenic Modulation', 'Intact Renal OCT2 Clearance', 'Stable Glycemic Effect'],
      summary: 'Coffee methylxanthines and chlorogenic acids exert negligible competitive effect on organic cation transporters (OCT1/OCT2) at dietary beverage concentrations. Metformin total exposure and HbA1c-lowering efficacy remain clinically unchanged.',
      guidance: 'Clinical Action: Safe to drink black coffee normally; monitor added sugars for glycemic control.',
      drugAttScale: 0.60,
      foodAttScale: 0.64
    },
    'warfarin|avocado': {
      risk: 'neutral',
      verdict: 'Neutral — Monitor Consistency',
      aucShift: '0.97x INR',
      severity: 'NON-SIGNIFICANT',
      confidence: '93.7%',
      bridgeLabel: 'Low-Moderate Vit K₁ (~21 µg)',
      pathways: ['Trace Phylloquinone (~21 µg)', 'Steady-State Equilibrium', 'Monounsaturated Matrix'],
      summary: 'A standard avocado portion supplies modest Vitamin K₁ (~21 µg/100g)—over 20× lower than spinach. Consumed in normal portion sizes, it produces minimal steady-state fluctuation in VKORC1 clotting factor synthesis.',
      guidance: 'Clinical Action: No need for strict avoidance; maintain consistent moderate portions week-to-week.',
      drugAttScale: 0.62,
      foodAttScale: 0.62
    },
    'amoxicillin|milk': {
      risk: 'neutral',
      verdict: 'Neutral — No Chelation Risk',
      aucShift: '0.96x AUC',
      severity: 'NON-SIGNIFICANT',
      confidence: '96.5%',
      bridgeLabel: 'Non-Chelating β-Lactam',
      pathways: ['No Ca²⁺ Coordination Ring', 'PEPT1 Transport Intact', 'Slightly Slower Tmax'],
      summary: 'Unlike tetracyclines or fluoroquinolones, amoxicillin\'s strained β-lactam ring and monodentate carboxyl lack a rigid bidentate chelation pocket for divalent calcium. Whole milk slightly slows gastric emptying without reducing total antibiotic absorption.',
      guidance: 'Clinical Action: Safe to take with milk or light dairy to minimize stomach upset.',
      drugAttScale: 0.58,
      foodAttScale: 0.54
    },
    'metformin|alcohol': {
      risk: 'unsafe',
      verdict: 'High Risk — Lactic Acidosis Warning',
      aucShift: '+Lactate',
      severity: 'HIGH / MAJOR',
      confidence: '97.9%',
      bridgeLabel: 'Dual Lactate Clearance Block',
      pathways: ['Hepatic NADH/NAD⁺ Shift', 'Gluconeogenesis Suppression', 'MALA Risk'],
      summary: 'Ethanol oxidation via alcohol dehydrogenase floods hepatocytes with NADH, halting pyruvate-to-glucose conversion and impairing lactate clearance. Combined with metformin\'s inhibition of mitochondrial Complex I, excess alcohol markedly increases risk of metformin-associated lactic acidosis (MALA).',
      guidance: 'Clinical Action: Avoid binge or heavy alcohol consumption entirely while taking metformin.',
      drugAttScale: 1.0,
      foodAttScale: 1.0
    },
    'lisinopril|bananas': {
      risk: 'unsafe',
      verdict: 'Caution — Hyperkalemia Risk',
      aucShift: '+Serum K⁺',
      severity: 'MODERATE-HIGH',
      confidence: '95.1%',
      bridgeLabel: 'Aldosterone-K⁺ Additive Load',
      pathways: ['ACE → ↓Aldosterone', 'Impaired Renal K⁺ Excretion', 'Hyperkalemia Risk'],
      summary: 'Lisinopril blocks angiotensin II formation and reduces aldosterone secretion, decreasing renal potassium excretion in the collecting duct. High dietary potassium loads from multiple bananas or KCl salt substitutes can push serum potassium above 5.5 mEq/L, risking cardiac conduction disturbances.',
      guidance: 'Clinical Action: Limit high-potassium foods such as multiple bananas or potassium salt substitutes; choose Gala apples or blueberries instead.',
      drugAttScale: 0.92,
      foodAttScale: 0.96
    },
    'levothyroxine|coffee': {
      risk: 'unsafe',
      verdict: 'Separate by 60 Minutes',
      aucShift: '-30% F',
      severity: 'MODERATE-HIGH',
      confidence: '96.8%',
      bridgeLabel: 'Luminal T₄ Sequestration',
      pathways: ['Polyphenol Adsorption', 'Elevated Gastric pH', 'Reduced Duodenal T₄ Uptake'],
      summary: 'Coffee alkaloids and chlorogenic acid polyphenols transiently bind levothyroxine in the stomach and accelerate intestinal transit, reducing oral T₄ absorption by 25–36% when co-ingested simultaneously and potentially elevating TSH.',
      guidance: 'Clinical Action: Take levothyroxine with plain water first, and wait at least 60 minutes before drinking coffee.',
      drugAttScale: 0.95,
      foodAttScale: 0.90
    }
  };

  /* ------------------------------------------------------------------------
     3. Normalization & Pharmacology Reasoning Engine
     ------------------------------------------------------------------------ */
  const PharmacologyEngine = {
    normalizeDrugKey(raw) {
      const s = raw.trim().toLowerCase();
      if (!s) return null;
      if (s.includes('atorva') || s.includes('lipitor') || s.includes('atv')) return 'atorvastatin';
      if (s.includes('simva') || s.includes('zocor') || s.includes('lovastatin')) return 'simvastatin';
      if (s.includes('warfarin') || s.includes('coumadin')) return 'warfarin';
      if (s.includes('cipro') || s.includes('levofloxacin') || s.includes('floxacin') || s.includes('tetracycline') || s.includes('doxycycline')) return 'ciprofloxacin';
      if (s.includes('iron') || s.includes('ferrous') || s.includes('fe ')) return 'ferrous_sulfate';
      if (s.includes('ibuprofen') || s.includes('advil') || s.includes('motrin') || s.includes('naproxen')) return 'ibuprofen';
      if (s.includes('metformin') || s.includes('glucophage')) return 'metformin';
      if (s.includes('levothyroxine') || s.includes('synthroid') || s.includes('thyroxine')) return 'levothyroxine';
      if (s.includes('lisinopril') || s.includes('enalapril') || s.includes('ramipril') || s.includes('spironolactone')) return 'lisinopril';
      if (s.includes('amoxicillin') || s.includes('penicillin') || s.includes('augmentin')) return 'amoxicillin';
      return null;
    },

    normalizeFoodKey(raw) {
      const s = raw.trim().toLowerCase();
      if (!s) return null;
      if (s.includes('grapefruit') || s.includes('pomelo') || s.includes('seville')) return 'grapefruit';
      if (s.includes('oat') || s.includes('bran') || s.includes('cereal') || s.includes('fiber')) return 'oatmeal';
      if (s.includes('almond milk') || s.includes('water') || s.includes('chamomile') || s.includes('cucumber') || s.includes('rice') || s.includes('carrot')) return 'gala_apples';
      if (s.includes('apple') || s.includes('gala') || s.includes('pear') || s.includes('blueberr')) return 'gala_apples';
      if (s.includes('orange') || s.includes('navel') || s.includes('clementine') || s.includes('strawberr') || s.includes('bell pepper') || s.includes('vitamin c')) return 'sweet_oranges';
      if (s.includes('spinach') || s.includes('kale') || s.includes('collard') || s.includes('swiss chard') || s.includes('broccoli')) return 'spinach';
      if (s.includes('milk') || s.includes('dairy') || s.includes('yogurt') || s.includes('calcium') || (s.includes('cheese') && !s.includes('aged'))) return 'milk';
      if (s.includes('aged') || s.includes('cheddar') || s.includes('salami') || s.includes('parmesan')) return 'aged_cheese';
      if (s.includes('coffee') || s.includes('espresso') || s.includes('latte') || s.includes('caffeine') || s.includes('black tea')) return 'coffee';
      if (s.includes('avocado') || s.includes('olive') || s.includes('lettuce')) return 'avocado';
      if (s.includes('banana') || s.includes('plantain') || s.includes('potassium')) return 'bananas';
      if (s.includes('wine') || s.includes('beer') || s.includes('alcohol') || s.includes('vodka') || s.includes('whiskey')) return 'alcohol';
      return null;
    },

    analyze(rawDrug, rawFood) {
      const drugKey = this.normalizeDrugKey(rawDrug);
      const foodKey = this.normalizeFoodKey(rawFood);

      const drugProfile = drugKey
        ? { ...DRUG_PROFILES[drugKey], displayInput: rawDrug.trim() }
        : {
          display: rawDrug.trim(),
          displayInput: rawDrug.trim(),
          class: 'general_small_molecule',
          moleculeKey: null,
          defaultAlts: DRUG_PROFILES.atorvastatin.defaultAlts
        };

      const foodProfile = foodKey
        ? { ...FOOD_PROFILES[foodKey], displayInput: rawFood.trim() }
        : {
          display: rawFood.trim(),
          displayInput: rawFood.trim(),
          category: 'neutral_dietary',
          moleculeKey: null
        };

      // 1) Exact curated match
      const pairId = `${drugKey}|${foodKey}`;
      if (drugKey && foodKey && CURATED_PAIRS[pairId]) {
        return {
          ...CURATED_PAIRS[pairId],
          drugName: rawDrug.trim() || drugProfile.display,
          foodName: rawFood.trim() || foodProfile.display,
          drugMolecule: MOLECULES[drugProfile.moleculeKey],
          foodMolecule: MOLECULES[foodProfile.moleculeKey],
          alternatives: drugProfile.defaultAlts
        };
      }

      // 2) Class-based mechanistic inference
      return this.inferFromClasses(rawDrug.trim(), rawFood.trim(), drugProfile, foodProfile);
    },

    inferFromClasses(drugName, foodName, drugProfile, foodProfile) {
      const dClass = drugProfile.class;
      const fCat = foodProfile.category;

      let result;

      if (dClass === 'statin_cyp3a4' && fCat === 'furanocoumarin') {
        result = CURATED_PAIRS['atorvastatin|grapefruit'];
      } else if (dClass === 'vka_anticoagulant' && fCat === 'high_vit_k') {
        result = CURATED_PAIRS['warfarin|spinach'];
      } else if ((dClass === 'fluoroquinolone' || dClass === 'thyroid' || dClass === 'iron_supplement') && fCat === 'high_calcium') {
        result = dClass === 'fluoroquinolone'
          ? CURATED_PAIRS['ciprofloxacin|milk']
          : {
            risk: 'unsafe',
            verdict: 'Separate by 2–4 Hours',
            aucShift: '-35% Uptake',
            severity: 'MODERATE-HIGH',
            confidence: '95.8%',
            bridgeLabel: 'Calcium Luminal Interference',
            pathways: ['Divalent Ca²⁺ Complexation', 'Competitive DMT1 / Luminal Binding', 'Reduced Bioavailability'],
            summary: `Divalent calcium ions (Ca²⁺) and casein proteins in ${foodName} compete with and bind ${drugName} in the upper gastrointestinal lumen, significantly impairing mucosal transport and reducing systemic bioavailability.`,
            guidance: `Clinical Action: Separate ${drugName} from dairy or calcium-rich foods by at least 2–4 hours.`,
            drugAttScale: 0.94,
            foodAttScale: 0.96
          };
      } else if (dClass === 'ace_inhibitor' && fCat === 'high_potassium') {
        result = CURATED_PAIRS['lisinopril|bananas'];
      } else if (dClass === 'iron_supplement' && (fCat === 'citrus_sweet' || fCat === 'safe_fruit')) {
        result = CURATED_PAIRS['ferrous_sulfate|sweet_oranges'];
      } else if (dClass === 'iron_supplement' && fCat === 'caffeine_polyphenol') {
        result = {
          risk: 'unsafe',
          verdict: 'Avoid Together — Polyphenol Binding',
          aucShift: '-55% Fe²⁺',
          severity: 'MODERATE-HIGH',
          confidence: '95.0%',
          bridgeLabel: 'Polyphenol Iron Chelation',
          pathways: ['Chlorogenic Tannin Chelation', 'Non-Heme Precipitation', 'DMT1 Blockade'],
          summary: `${foodName} contains polyphenols and chlorogenic acids that tightly chelate free iron ions in the stomach lumen, forming non-absorbable iron-polyphenol complexes and cutting ${drugName} bioavailability by 40–60%.`,
          guidance: `Clinical Action: Separate ${drugName} from ${foodName} by at least 2 hours, or pair instead with Sweet Navel Oranges.`,
          drugAttScale: 0.95,
          foodAttScale: 0.90
        };
      } else if (
        fCat === 'safe_fruit' ||
        fCat === 'citrus_sweet' ||
        (fCat === 'high_vit_k' && dClass !== 'vka_anticoagulant') ||
        (fCat === 'high_potassium' && dClass !== 'ace_inhibitor')
      ) {
        result = {
          risk: 'safe',
          verdict: 'Safe Dietary Pairing',
          aucShift: '1.00x AUC',
          severity: 'COMPATIBLE',
          confidence: '96.2%',
          bridgeLabel: 'Zero Metabolic Interference',
          pathways: ['Intact CYP450 Enzymes', 'No Cation Chelation', 'Normal Bioavailability'],
          summary: `${foodName} does not introduce furanocoumarin suicide inhibitors, conflicting receptor antagonists, or problematic chelating minerals for ${drugName}. Pharmacokinetic clearance and therapeutic plasma profile remain steady and predictable.`,
          guidance: `Clinical Action: Safe for routine co-administration alongside ${drugName}.`,
          drugAttScale: 0.34,
          foodAttScale: 0.30
        };
      } else if (fCat === 'alcohol') {
        result = {
          risk: 'unsafe',
          verdict: 'Avoid Co-Administration',
          aucShift: 'Hepatic Stress',
          severity: 'HIGH / MAJOR',
          confidence: '94.5%',
          bridgeLabel: 'CYP2E1 & CNS / Hepatic Load',
          pathways: ['Hepatic Redox Shift', 'Competitive Clearance', 'Additive Adverse Risk'],
          summary: `Ethanol competes for hepatic metabolic enzymes and increases gastrointestinal mucosal permeability while altering redox balance. Combining ${drugName} with ${foodName} elevates systemic side-effect risk.`,
          guidance: `Clinical Action: Avoid alcoholic beverages while taking ${drugName}.`,
          drugAttScale: 0.90,
          foodAttScale: 0.92
        };
      } else if (fCat === 'soluble_fiber' || fCat === 'caffeine_polyphenol' || fCat === 'moderate_vit_k') {
        result = {
          risk: 'neutral',
          verdict: 'Neutral — Non-Significant Shift',
          aucShift: '0.95x AUC',
          severity: 'NON-SIGNIFICANT',
          confidence: '92.4%',
          bridgeLabel: 'Mild Gastric Transit Modulation',
          pathways: ['Negligible CYP Interference', 'Minor Tmax Delay', 'Preserved Total Exposure'],
          summary: `${foodName} introduces mild dietary fiber or polyphenol matrix effects that can modestly adjust gastric emptying speed for ${drugName}, without clinically meaningful disruption to hepatic clearance or overall therapeutic AUC.`,
          guidance: `Clinical Action: Safe in normal portions; keep meal timing consistent if sensitive to minor absorption shifts.`,
          drugAttScale: 0.60,
          foodAttScale: 0.58
        };
      } else {
        // General low-risk neutral / compatible baseline
        result = {
          risk: 'neutral',
          verdict: 'Neutral — Standard Dietary Matrix',
          aucShift: '0.98x AUC',
          severity: 'NON-SIGNIFICANT',
          confidence: '90.8%',
          bridgeLabel: 'Low Interaction Potential',
          pathways: ['No Known Enzyme Blockade', 'Normal GI Absorption', 'Standard Monitoring'],
          summary: `No major mechanism-based CYP3A4 inhibition, VKORC1 antagonism, or divalent cation chelation pathway is triggered between ${drugName} and ${foodName}. Total systemic exposure remains stable within standard dietary ranges.`,
          guidance: `Clinical Action: Generally compatible; follow label instructions regarding empty-stomach vs. fed administration for ${drugName}.`,
          drugAttScale: 0.52,
          foodAttScale: 0.52
        };
      }

      return {
        ...result,
        riskScore: result.riskScore !== undefined ? result.riskScore : this.computeRiskScore(result.risk, result.severity, result.confidence),
        drugName,
        foodName,
        drugMolecule: (drugProfile.moleculeKey && MOLECULES[drugProfile.moleculeKey]) || { name: drugName, formula: '', roleLabel: 'DRUG', atoms: [], bonds: [], available: false },
        foodMolecule: (foodProfile.moleculeKey && MOLECULES[foodProfile.moleculeKey]) || { name: foodName, formula: '', roleLabel: 'FOOD BIOACTIVE', atoms: [], bonds: [], available: false },
        alternatives: drugProfile.defaultAlts
      };
    },

    computeRiskScore(risk, severity = '', confidence = '95%', drugName = '', foodName = '') {
      const confVal = parseFloat(confidence) / 100 || 0.95;
      const sev = (severity || '').toUpperCase();
      const pairSig = `${(drugName || '').trim().toLowerCase()}|${(foodName || '').trim().toLowerCase()}`;
      let hVal = 0;
      for (let i = 0; i < pairSig.length; i++) {
        hVal = (hVal * 31 + pairSig.charCodeAt(i) * (i + 1)) % 1000003;
      }
      const hashOffset = ((hVal % 1000) / 1000.0 - 0.5) * 8.0;

      if (!drugName && !foodName) {
        if (risk === 'unsafe') {
          if (sev.includes('CRITICAL')) return Math.max(90, Math.min(99, Math.round(93 + (confVal - 0.9) * 50)));
          if (sev.includes('HIGH') || sev.includes('MAJOR')) return Math.max(75, Math.min(94, Math.round(87 + (confVal - 0.9) * 50)));
          return Math.max(70, Math.min(84, Math.round(75 + (confVal - 0.9) * 40)));
        }
        if (risk === 'safe') {
          return Math.max(5, Math.min(39, Math.round(22 - (confVal - 0.9) * 150)));
        }
        return Math.max(40, Math.min(69, Math.round(50 + (confVal - 0.9) * 100)));
      }

      if (risk === 'unsafe') {
        if (sev.includes('CRITICAL')) {
          return Math.max(90, Math.min(99, Math.round(93 + (confVal - 0.9) * 35 + hashOffset * 0.5)));
        }
        if (sev.includes('HIGH') || sev.includes('MAJOR')) {
          return Math.max(75, Math.min(94, Math.round(84 + (confVal - 0.9) * 45 + hashOffset)));
        }
        return Math.max(70, Math.min(84, Math.round(76 + (confVal - 0.9) * 35 + hashOffset)));
      }
      if (risk === 'safe') {
        if (sev.includes('COMPATIBLE') || sev.includes('NEGLIGIBLE')) {
          return Math.max(5, Math.min(32, Math.round(16 - (confVal - 0.9) * 35 + hashOffset * 1.2)));
        }
        return Math.max(10, Math.min(38, Math.round(24 - (confVal - 0.9) * 25 + hashOffset * 1.2)));
      }
      // Neutral / Caution
      if (sev.includes('MINOR') || sev.includes('MILD') || sev.includes('NON-SIGNIFICANT')) {
        let sc = Math.round(47 + (confVal - 0.9) * 30 + hashOffset * 1.5);
        if (sc === 55) sc = (hVal % 2 === 0) ? 54 : 56;
        return Math.max(40, Math.min(56, sc));
      }
      let sc = Math.round(55 + (confVal - 0.9) * 35 + hashOffset * 1.8);
      if (sc === 55) sc = (hVal % 2 === 0) ? 54 : 56;
      return Math.max(42, Math.min(69, sc));
    }
  };

  /* ------------------------------------------------------------------------
     4. 2D SVG Molecular Structure + Attention Heatmap Renderer
     ------------------------------------------------------------------------ */
  const MolecularRenderer = {
    getRiskColor(risk) {
      if (risk === 'unsafe') return '#D94B3D';
      if (risk === 'neutral') return '#D6A642';
      return '#27845E';
    },

    renderSVG(molecule, risk, scaleFactor, panelPrefix) {
      if (!molecule || !molecule.atoms || molecule.atoms.length === 0 || molecule.available === false) {
        return {
          svg: `
            <div class="molecule-unavailable-card">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="unavailable-icon" aria-hidden="true">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"></line>
              </svg>
              <p class="molecule-unavailable-text">Molecular structure unavailable.</p>
            </div>
          `,
          defaultNote: 'No structural coordinates available for this substrate.'
        };
      }

      const heatColor = this.getRiskColor(risk);
      const gradId = `heat-${panelPrefix}-${Math.random().toString(36).slice(2, 7)}`;

      // Radial gradient definition for soft Gaussian-like attention blobs
      const defs = `
        <defs>
          <radialGradient id="${gradId}" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="${heatColor}" stop-opacity="0.78" />
            <stop offset="48%" stop-color="${heatColor}" stop-opacity="0.34" />
            <stop offset="100%" stop-color="${heatColor}" stop-opacity="0" />
          </radialGradient>
        </defs>
      `;

      // Layer 1: Attention heatmap blobs scaled by node weight * scaleFactor
      const attentionBlobs = molecule.atoms
        .map((atom) => {
          const weight = Math.min(1, Math.max(0.12, atom.att * scaleFactor));
          if (weight < 0.22) return '';
          const radius = 14 + weight * 24;
          return `<circle cx="${atom.x}" cy="${atom.y}" r="${radius.toFixed(1)}" fill="url(#${gradId})" opacity="${(0.35 + weight * 0.65).toFixed(2)}" />`;
        })
        .join('');

      // Layer 2: Chemical Bonds (single, double, coordination dashed)
      const bondLines = molecule.bonds
        .map(([i, j, order]) => {
          const a = molecule.atoms[i];
          const b = molecule.atoms[j];
          if (!a || !b) return '';

          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const len = Math.hypot(dx, dy) || 1;
          const nx = (-dy / len) * 2.4;
          const ny = (dx / len) * 2.4;

          const avgAtt = ((a.att + b.att) / 2) * scaleFactor;
          const aura =
            avgAtt >= 0.62
              ? `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${heatColor}" stroke-width="6" stroke-linecap="round" opacity="0.22" class="attention-layer" />`
              : '';

          if (order === 3) {
            return `${aura}<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#24707A" stroke-width="1.8" stroke-dasharray="4 3.5" stroke-linecap="round" />`;
          }
          if (order === 2) {
            return `
              ${aura}
              <line x1="${(a.x + nx).toFixed(1)}" y1="${(a.y + ny).toFixed(1)}" x2="${(b.x + nx).toFixed(1)}" y2="${(b.y + ny).toFixed(1)}" stroke="#1B4A5A" stroke-width="1.85" stroke-linecap="round" />
              <line x1="${(a.x - nx).toFixed(1)}" y1="${(a.y - ny).toFixed(1)}" x2="${(b.x - nx).toFixed(1)}" y2="${(b.y - ny).toFixed(1)}" stroke="#1B4A5A" stroke-width="1.85" stroke-linecap="round" />
            `;
          }
          return `${aura}<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#1B4A5A" stroke-width="2" stroke-linecap="round" />`;
        })
        .join('');

      // Layer 3: Heteroatom text knockouts + interactive attention hotspots
      const atomNodes = molecule.atoms
        .map((atom, idx) => {
          const weight = Math.min(0.99, Math.max(0.08, atom.att * scaleFactor));
          const labelMarkup = atom.label
            ? `
              <circle cx="${atom.x}" cy="${atom.y}" r="${atom.label.length > 2 ? 12 : 9.5}" fill="#FFFFFF" />
              <text
                x="${atom.x}"
                y="${atom.y + 3.5}"
                text-anchor="middle"
                font-family="'JetBrains Mono', monospace"
                font-size="${atom.label.length > 3 ? 8.5 : 10}"
                font-weight="700"
                fill="${atom.label.includes('Fe') || atom.label.includes('Ca') || atom.label.includes('K') ? '#24707A' : '#1A2B21'}"
              >${atom.label}</text>
            `
            : '';

          const hotspotNote = atom.note || `Substructure node #${idx + 1} (${atom.label || 'C-skeleton'})`;
          const interactive = atom.note || weight >= 0.65
            ? `
              <g class="atom-hotspot" data-note="${this.escapeAttr(hotspotNote)}" data-weight="${weight.toFixed(2)}" tabindex="0" role="button" aria-label="${this.escapeAttr(hotspotNote)}">
                <circle class="atom-hotspot-ring" cx="${atom.x}" cy="${atom.y}" r="14" fill="none" stroke="${heatColor}" stroke-width="2" stroke-dasharray="3 2" />
                <circle cx="${atom.x}" cy="${atom.y}" r="14" fill="transparent" />
              </g>
            `
            : '';

          return `${labelMarkup}${interactive}`;
        })
        .join('');

      // Find top-attention note as default readout
      const topAtom = [...molecule.atoms]
        .filter((a) => a.note)
        .sort((a, b) => b.att - a.att)[0];

      const defaultNote = topAtom
        ? `α = ${Math.min(0.99, topAtom.att * scaleFactor).toFixed(2)} — ${topAtom.note}`
        : `Peak attention α = ${(0.82 * scaleFactor).toFixed(2)} across functional ring`;

      return {
        svg: `
          <svg class="molecule-svg" viewBox="-8 -4 358 224" role="img" aria-label="2D chemical structure and attention heatmap of ${this.escapeAttr(molecule.name)}">
            ${defs}
            <g class="attention-layer">${attentionBlobs}</g>
            <g class="bond-layer">${bondLines}</g>
            <g class="atom-layer">${atomNodes}</g>
          </svg>
        `,
        defaultNote
      };
    },

    escapeAttr(str) {
      return String(str).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
    }
  };

  /* ------------------------------------------------------------------------
     5. 3-State Speedometer Gauge Controller
     ------------------------------------------------------------------------ */
  const GaugeController = {
    getAngle(risk) {
      if (risk === 'unsafe') return -60; // Left (Red)
      if (risk === 'neutral') return 0;  // Perfectly Center (Yellow)
      return 60;                         // Right (Green)
    },

    renderMarkup(result) {
      const riskLabel =
        result.risk === 'unsafe' ? 'UNSAFE • NEGATIVE' :
          result.risk === 'neutral' ? 'NEUTRAL • MINOR' :
            'SAFE • COMPATIBLE';

      const pillClass = `is-${result.risk}`;

      return `
        <div class="card-head">
          <div>
            <span class="eyebrow-tag">3-STATE RISK TELEMETRY</span>
            <h2 class="card-title">Interaction Risk Meter</h2>
          </div>
          <span class="risk-pill ${pillClass}">${riskLabel}</span>
        </div>

        <div class="gauge-stage">
          <svg class="gauge-svg" viewBox="0 0 300 176" role="img" aria-label="3-State Risk Gauge showing ${riskLabel}">
            <!-- Left Zone: Unsafe / Red (#D94B3D) [-90° to -32°] -->
            <path
              d="M 42 148 A 108 108 0 0 1 92.8 56.4"
              fill="none"
              stroke="#D94B3D"
              stroke-width="22"
              stroke-linecap="butt"
              opacity="${result.risk === 'unsafe' ? '1' : '0.32'}"
            />
            <!-- Center Zone: Neutral / Yellow (#D6A642) [-28° to +28°] -->
            <path
              d="M 99.3 52.7 A 108 108 0 0 1 200.7 52.7"
              fill="none"
              stroke="#D6A642"
              stroke-width="22"
              stroke-linecap="butt"
              opacity="${result.risk === 'neutral' ? '1' : '0.34'}"
            />
            <!-- Right Zone: Safe / Green (#27845E) [+32° to +90°] -->
            <path
              d="M 207.2 56.4 A 108 108 0 0 1 258 148"
              fill="none"
              stroke="#27845E"
              stroke-width="22"
              stroke-linecap="butt"
              opacity="${result.risk === 'safe' ? '1' : '0.32'}"
            />

            <!-- Precision Inner Tick Marks -->
            <g stroke="#1B4A5A" stroke-width="1.5" opacity="0.45">
              <line x1="60" y1="148" x2="68" y2="148" />
              <line x1="72" y1="103" x2="79" y2="107" />
              <line x1="105" y1="70" x2="109" y2="77" />
              <line x1="150" y1="58" x2="150" y2="67" />
              <line x1="195" y1="70" x2="191" y2="77" />
              <line x1="228" y1="103" x2="221" y2="107" />
              <line x1="240" y1="148" x2="232" y2="148" />
            </g>

            <!-- Zone Labels -->
            <text x="36" y="167" text-anchor="middle" class="gauge-zone-label">UNSAFE</text>
            <text x="150" y="26" text-anchor="middle" class="gauge-zone-label">NEUTRAL</text>
            <text x="264" y="167" text-anchor="middle" class="gauge-zone-label">SAFE</text>

            <!-- Animated Tapered Needle (0° = straight vertical UP) -->
            <g class="gauge-needle-group" id="gauge-needle-group" style="transform: rotate(-88deg);">
              <polygon points="150,48 155,148 145,148" fill="#1A2B21" />
              <circle cx="150" cy="148" r="11" fill="#1B4A5A" />
              <circle cx="150" cy="148" r="5" fill="#FFFFFF" />
            </g>
          </svg>

          <div class="gauge-readout">
            <div class="gauge-verdict">${result.verdict}</div>
          </div>

          <div class="gauge-metrics-row">
            <div class="gauge-metric">
              <span class="gauge-metric-label">Interaction Risk Score</span>
              <span class="gauge-metric-val">${result.riskScore !== undefined ? result.riskScore : PharmacologyEngine.computeRiskScore(result.risk, result.severity, result.confidence, result.drugName, result.foodName)}/100</span>
            </div>
            <div class="gauge-metric">
              <span class="gauge-metric-label">Severity</span>
              <span class="gauge-metric-val">${result.severity}</span>
            </div>
            <div class="gauge-metric">
              <span class="gauge-metric-label">Model Conf.</span>
              <span class="gauge-metric-val">${result.confidence}</span>
            </div>
          </div>
        </div>
      `;
    },

    animateNeedle(risk) {
      const needle = document.getElementById('gauge-needle-group');
      if (!needle) return;
      const targetDeg = this.getAngle(risk);
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          needle.style.transform = `rotate(${targetDeg}deg)`;
        });
      });
    }
  };

  /* ------------------------------------------------------------------------
     6. Webcam Capture & Real Optical Character Recognition (OCR) Controller
     ------------------------------------------------------------------------ */
  const WebcamController = {
    stream: null,
    hasCaptured: false,
    currentOcrResult: null,
    selectedCandidate: null,

    els: {
      video: document.getElementById('webcam-video'),
      captureCanvas: document.getElementById('capture-canvas'),
      reticle: document.getElementById('camera-reticle'),
      fallbackOverlay: document.getElementById('camera-fallback-overlay'),
      fallbackMsg: document.getElementById('camera-fallback-msg'),
      statusPill: document.getElementById('camera-status-pill'),
      snapBtn: document.getElementById('snap-photo-btn'),
      retakeBtn: document.getElementById('retake-photo-btn'),
      visionBadge: document.getElementById('vision-status-badge'),
      visionImprint: document.getElementById('vision-imprint-text'),
      webcamDrugInput: document.getElementById('webcam-drug-input'),
      flash: document.getElementById('capture-flash'),
      // OCR verification elements
      verificationCard: document.getElementById('ocr-verification-card'),
      verificationDrugName: document.getElementById('verification-drug-name'),
      verificationConfidenceVal: document.getElementById('verification-confidence-val'),
      verificationExtractedText: document.getElementById('verification-extracted-text'),
      confirmBtn: document.getElementById('ocr-confirm-btn'),
      scanAgainBtn: document.getElementById('ocr-scan-again-btn'),
      // OCR candidates elements
      candidatesContainer: document.getElementById('ocr-candidates-container'),
      candidatesList: document.getElementById('ocr-candidates-list'),
      // OCR error elements
      errorCard: document.getElementById('ocr-error-card'),
      errorMsg: document.getElementById('ocr-error-msg'),
      errorRetryBtn: document.getElementById('ocr-error-retry-btn')
    },

    async start() {
      this.hasCaptured = false;
      this.currentOcrResult = null;
      this.selectedCandidate = null;
      this.resetOcrDisplay();

      this.els.captureCanvas.hidden = true;
      this.els.retakeBtn.hidden = true;
      this.els.snapBtn.hidden = false;
      this.els.reticle.hidden = false;
      this.els.fallbackOverlay.hidden = true;

      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        this.els.statusPill.textContent = 'CAMERA UNAVAILABLE';
        this.els.video.hidden = true;
        this.els.fallbackOverlay.hidden = false;
        this.els.fallbackMsg.textContent =
          'Camera API is not supported in this browser. Please upload a clear photo of your medication label.';
        return;
      }

      this.els.statusPill.textContent = 'REQUESTING CAMERA...';

      // Progressive constraint fallback:
      // 1. Rear camera preferred on mobile (ideal constraint, non-fatal if unsupported)
      // 2. User front-facing camera on laptops/desktops
      // 3. Any standard video feed
      const constraintCandidates = [
        { video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false },
        { video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false },
        { video: true, audio: false }
      ];

      let stream = null;
      let lastErr = null;

      for (const constraints of constraintCandidates) {
        try {
          stream = await navigator.mediaDevices.getUserMedia(constraints);
          if (stream) break;
        } catch (err) {
          lastErr = err;
          // Continue to next fallback constraint
        }
      }

      if (!stream) {
        console.warn('All camera constraint attempts failed:', lastErr);
        this.els.statusPill.textContent = 'CAMERA UNAVAILABLE';
        this.els.video.hidden = true;
        this.els.fallbackOverlay.hidden = false;

        if (lastErr && (lastErr.name === 'NotAllowedError' || lastErr.name === 'PermissionDeniedError')) {
          this.els.fallbackMsg.textContent =
            'Camera permission was denied. Please allow camera permissions in your browser address bar, or upload a clear photo.';
        } else if (lastErr && (lastErr.name === 'NotFoundError' || lastErr.name === 'DevicesNotFoundError')) {
          this.els.fallbackMsg.textContent =
            'No webcam hardware detected on this device. Please upload a clear photo of your medication label.';
        } else {
          this.els.fallbackMsg.textContent =
            'No webcam detected or camera permission declined. Please upload a clear photo of your medication label.';
        }
        return;
      }

      this.stream = stream;
      this.els.video.hidden = false;
      this.els.fallbackOverlay.hidden = true;
      this.els.video.srcObject = this.stream;
      this.els.video.setAttribute('playsinline', 'true');
      this.els.video.setAttribute('autoplay', 'true');
      this.els.video.muted = true;
      this.els.statusPill.textContent = 'LIVE WEBCAM FEED';

      try {
        await this.els.video.play();
      } catch (playErr) {
        console.warn('Video auto-playback resume notice:', playErr);
      }
    },

    stop() {
      if (this.stream) {
        this.stream.getTracks().forEach((track) => track.stop());
        this.stream = null;
      }
      this.els.video.srcObject = null;
    },

    retake() {
      this.hasCaptured = false;
      this.currentOcrResult = null;
      this.selectedCandidate = null;
      this.resetOcrDisplay();

      if (this.stream) {
        this.els.captureCanvas.hidden = true;
        this.els.video.hidden = false;
        this.els.reticle.hidden = false;
        this.els.snapBtn.hidden = false;
        this.els.retakeBtn.hidden = true;
        this.els.statusPill.textContent = 'LIVE WEBCAM FEED';
      } else {
        this.start();
      }
    },

    resetOcrDisplay() {
      if (this.els.verificationCard) this.els.verificationCard.hidden = true;
      if (this.els.candidatesContainer) this.els.candidatesContainer.hidden = true;
      if (this.els.errorCard) this.els.errorCard.hidden = true;
      this.els.visionBadge.textContent = 'AWAITING CAPTURE';
      this.els.visionBadge.style.backgroundColor = '';
      this.els.visionBadge.style.color = '';
      this.els.visionImprint.textContent = 'Snap or upload a clear photo of your medication';
      this.els.webcamDrugInput.value = '';
    },

    async snapPhoto() {
      const cap = this.els.captureCanvas;
      const ctx = cap.getContext('2d');
      const hasStream = Boolean(this.stream && !this.els.video.hidden);

      if (!hasStream) {
        this.els.fallbackOverlay.hidden = false;
        this.els.fallbackMsg.textContent = 'Please enable camera access or upload an image file.';
        return;
      }

      // Preserve native camera frame resolution for superior OCR text extraction
      const nativeW = this.els.video.videoWidth || 1280;
      const nativeH = this.els.video.videoHeight || 720;
      cap.width = nativeW;
      cap.height = nativeH;

      ctx.drawImage(this.els.video, 0, 0, nativeW, nativeH);

      // Flash effect
      this.els.flash.classList.remove('is-flashing');
      void this.els.flash.offsetWidth;
      this.els.flash.classList.add('is-flashing');

      this.hasCaptured = true;
      this.els.video.hidden = true;
      this.els.fallbackOverlay.hidden = true;
      this.els.captureCanvas.hidden = false;
      this.els.reticle.hidden = true;
      this.els.snapBtn.hidden = true;
      this.els.retakeBtn.hidden = false;
      this.els.statusPill.textContent = 'ANALYZING IMAGE (REAL OCR)...';

      cap.toBlob(async (blob) => {
        if (!blob) {
          this.handleOcrFailure('Failed to capture image data.');
          return;
        }
        await this.sendToOcrApi(blob);
      }, 'image/jpeg', 0.92);
    },

    async handleImageUpload(file) {
      if (!file) return;
      this.stop();

      // Ensure webcam pane is visible to show snapshot and OCR feedback
      if (DashboardUI && typeof DashboardUI.switchMode === 'function') {
        DashboardUI.switchMode('webcam');
      }

      const reader = new FileReader();
      reader.onload = (ev) => {
        const img = new Image();
        img.onload = async () => {
          const cap = this.els.captureCanvas;
          const ctx = cap.getContext('2d');
          
          // Fit comfortably on canvas maintaining aspect ratio, max 1600px
          const maxDim = 1600;
          let w = img.width;
          let h = img.height;
          if (w > maxDim || h > maxDim) {
            if (w > h) {
              h = Math.round((h * maxDim) / w);
              w = maxDim;
            } else {
              w = Math.round((w * maxDim) / h);
              h = maxDim;
            }
          }
          cap.width = w;
          cap.height = h;
          ctx.drawImage(img, 0, 0, w, h);

          this.hasCaptured = true;
          this.els.fallbackOverlay.hidden = true;
          this.els.video.hidden = true;
          this.els.captureCanvas.hidden = false;
          this.els.reticle.hidden = true;
          this.els.snapBtn.hidden = true;
          this.els.retakeBtn.hidden = false;
          this.els.statusPill.textContent = 'ANALYZING IMAGE (REAL OCR)...';

          cap.toBlob(async (blob) => {
            await this.sendToOcrApi(blob || file);
          }, 'image/jpeg', 0.92);
        };
        img.src = ev.target.result;
      };
      reader.readAsDataURL(file);
    },

    async sendToOcrApi(imageBlobOrFile) {
      this.resetOcrDisplay();
      this.els.visionBadge.textContent = 'SCANNING...';
      this.els.visionBadge.style.backgroundColor = 'var(--accent-primary)';
      this.els.visionBadge.style.color = '#FFFFFF';
      this.els.visionImprint.textContent = 'Running real optical character recognition...';

      try {
        const formData = new FormData();
        formData.append('file', imageBlobOrFile, 'medication_capture.jpg');

        const resp = await fetch('/api/ocr/scan', {
          method: 'POST',
          body: formData
        });

        if (!resp.ok) {
          const errData = await resp.json().catch(() => ({}));
          throw new Error(errData.detail || 'OCR service scan error.');
        }

        const data = await resp.json();
        this.processOcrResponse(data);
      } catch (err) {
        console.error('OCR scan failed:', err);
        this.handleOcrFailure(err.message || 'Unable to scan image. Please try again.');
      }
    },

    processOcrResponse(data) {
      this.currentOcrResult = data;
      this.els.statusPill.textContent = 'OCR COMPLETE';

      // 1. If scan was unsuccessful or recognized_drug is empty (e.g. non-medical, blurry)
      if (!data.success || !data.recognized_drug) {
        this.handleOcrFailure(data.message || 'Unable to identify a valid medication.');
        if (data.detected_text) {
          this.els.visionImprint.textContent = `Extracted Text: "${data.detected_text}"`;
        }
        return;
      }

      // 2. Multi-Drug Candidates Handling
      const candidates = data.candidates || [data.recognized_drug];
      if (candidates.length > 1) {
        this.renderCandidates(candidates, data.recognized_drug);
      } else {
        if (this.els.candidatesContainer) this.els.candidatesContainer.hidden = true;
        this.selectedCandidate = data.recognized_drug;
      }

      // 3. User Verification Card Step
      this.renderVerificationCard(this.selectedCandidate || data.recognized_drug, data.confidence, data.detected_text);
    },

    renderCandidates(candidates, defaultSelection) {
      if (!this.els.candidatesContainer || !this.els.candidatesList) return;
      this.els.candidatesContainer.hidden = false;
      this.els.candidatesList.innerHTML = '';
      this.selectedCandidate = defaultSelection || candidates[0];

      candidates.forEach((cand) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = `ocr-candidate-chip ${cand === this.selectedCandidate ? 'is-selected' : ''}`;
        btn.textContent = cand;
        btn.addEventListener('click', () => {
          this.selectedCandidate = cand;
          this.els.candidatesList.querySelectorAll('.ocr-candidate-chip').forEach((c) => c.classList.remove('is-selected'));
          btn.classList.add('is-selected');
          if (this.els.verificationDrugName) {
            this.els.verificationDrugName.textContent = cand;
          }
        });
        this.els.candidatesList.appendChild(btn);
      });
    },

    renderVerificationCard(drugName, confidence, detectedText) {
      if (this.els.errorCard) this.els.errorCard.hidden = true;
      if (!this.els.verificationCard) return;

      const confPct = Math.round(confidence * 100);
      if (this.els.verificationDrugName) this.els.verificationDrugName.textContent = drugName;
      if (this.els.verificationConfidenceVal) this.els.verificationConfidenceVal.textContent = `${confPct}%`;
      if (this.els.verificationExtractedText) {
        this.els.verificationExtractedText.textContent = detectedText || 'Legible packaging text detected';
      }
      this.els.verificationCard.hidden = false;

      this.els.visionBadge.textContent = `OCR: ${confPct}% CONFIDENCE`;
      this.els.visionImprint.textContent = detectedText ? `Text: ${detectedText}` : `${drugName} detected`;
    },

    confirmDetectedDrug() {
      const drugToConfirm = this.selectedCandidate || (this.currentOcrResult && this.currentOcrResult.recognized_drug);
      if (!drugToConfirm) return;

      this.els.webcamDrugInput.value = drugToConfirm;
      DashboardUI.syncDrugInputs(drugToConfirm);

      this.els.visionBadge.textContent = 'MEDICATION CONFIRMED';
      this.els.visionBadge.style.backgroundColor = 'var(--risk-safe)';
      this.els.visionBadge.style.color = '#FFFFFF';
      this.els.statusPill.textContent = 'READY TO ANALYZE';

      if (this.els.verificationCard) this.els.verificationCard.hidden = true;
      if (this.els.candidatesContainer) this.els.candidatesContainer.hidden = true;
    },

    handleOcrFailure(message) {
      this.resetOcrDisplay();
      this.els.visionBadge.textContent = 'NO MEDICATION';
      this.els.visionBadge.style.backgroundColor = 'var(--risk-unsafe)';
      this.els.visionBadge.style.color = '#FFFFFF';
      this.els.visionImprint.textContent = message;
      this.els.statusPill.textContent = 'RECOGNITION FAILED';
      this.els.webcamDrugInput.value = '';

      if (this.els.errorCard && this.els.errorMsg) {
        this.els.errorMsg.textContent = message;
        this.els.errorCard.hidden = false;
      }
    }
  };

  /* ------------------------------------------------------------------------
     7. Initial Login / Patient Profile Controller
     ------------------------------------------------------------------------ */
  const AuthController = {
    profile: null,
    mode: 'login', // 'login' | 'register'

    els: {
      landingScreen: document.getElementById('landing-screen'),
      landingLoginBtn: document.getElementById('landing-login-btn'),
      landingGetStartedBtn: document.getElementById('landing-get-started-btn'),
      backToLandingBtn: document.getElementById('auth-back-to-landing-btn'),
      authScreen: document.getElementById('auth-screen'),
      appShell: document.getElementById('app-shell'),
      form: document.getElementById('profile-setup-form'),
      tabLogin: document.getElementById('auth-tab-login'),
      tabRegister: document.getElementById('auth-tab-register'),
      authTitle: document.getElementById('auth-title'),
      authSubtitle: document.getElementById('auth-subtitle'),
      usernameInput: document.getElementById('user-name-input'),
      passwordInput: document.getElementById('user-password-input'),
      confirmPasswordGroup: document.getElementById('auth-confirm-password-group'),
      confirmPasswordInput: document.getElementById('user-confirm-password-input'),
      demographicsGroup: document.getElementById('auth-demographics-group'),
      ageInput: document.getElementById('user-age-input'),
      genderInput: document.getElementById('user-gender-input'),
      submitBtn: document.getElementById('auth-submit-btn'),
      submitLabel: document.getElementById('auth-submit-label'),
      toggleModeBtn: document.getElementById('auth-toggle-mode-btn'),
      errorMsg: document.getElementById('auth-error-msg'),
      patientChip: document.getElementById('patient-profile-chip')
    },

    async init() {
      // 1. Check for existing valid JWT on startup (Auto-Login)
      await this.checkAutoLogin();

      // 2. Landing page transitions
      const showAuth = (initialMode = 'login') => {
        this.switchMode(initialMode);
        if (this.els.landingScreen) this.els.landingScreen.hidden = true;
        this.els.authScreen.hidden = false;
        this.els.usernameInput.focus();
      };

      const showLanding = () => {
        if (this.els.landingScreen) this.els.landingScreen.hidden = false;
        this.els.authScreen.hidden = true;
        this.els.appShell.hidden = true;
      };

      this.els.landingLoginBtn?.addEventListener('click', () => showAuth('login'));
      this.els.landingGetStartedBtn?.addEventListener('click', () => showAuth('register'));
      this.els.backToLandingBtn?.addEventListener('click', showLanding);

      // 3. Tab switching
      this.els.tabLogin?.addEventListener('click', () => this.switchMode('login'));
      this.els.tabRegister?.addEventListener('click', () => this.switchMode('register'));
      this.els.toggleModeBtn?.addEventListener('click', () => {
        this.switchMode(this.mode === 'login' ? 'register' : 'login');
      });

      // 4. Form submission
      this.els.form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.handleAuth();
      });

      // Clear errors on input
      [
        this.els.usernameInput,
        this.els.passwordInput,
        this.els.confirmPasswordInput,
        this.els.ageInput,
        this.els.genderInput
      ].forEach((el) => {
        el?.addEventListener('input', () => {
          this.els.errorMsg.hidden = true;
        });
      });
    },

    async checkAutoLogin() {
      const token = localStorage.getItem('nutrichem_token');
      if (!token) return;

      try {
        const resp = await fetch('/api/auth/me', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (resp.ok) {
          const authData = await resp.json();
          const p = authData.profile || {};
          const uid = authData.user_id || 1;
          const uname = p.name || p.username || authData.username || 'Patient';
          this.profile = {
            id: uid,
            name: uname,
            username: authData.username || uname,
            age: p.age,
            gender: p.gender
          };
          localStorage.setItem('nutrichem_user_id', String(uid));
          this.enterDashboard();
        } else {
          // Token expired or invalid
          localStorage.removeItem('nutrichem_token');
          localStorage.removeItem('nutrichem_user_id');
        }
      } catch (err) {
        console.warn('Auto-login check note:', err);
      }
    },

    switchMode(targetMode) {
      this.mode = targetMode;
      this.els.errorMsg.hidden = true;

      if (this.mode === 'login') {
        // Tab styling
        if (this.els.tabLogin) {
          this.els.tabLogin.style.background = 'rgba(27,74,59,0.12)';
          this.els.tabLogin.style.color = 'var(--accent-primary)';
          this.els.tabLogin.style.fontWeight = '600';
        }
        if (this.els.tabRegister) {
          this.els.tabRegister.style.background = 'transparent';
          this.els.tabRegister.style.color = 'var(--text-muted)';
          this.els.tabRegister.style.fontWeight = '500';
        }

        // Titles & Subtitles
        if (this.els.authTitle) this.els.authTitle.textContent = 'Sign In to NutriChem';
        if (this.els.authSubtitle) {
          this.els.authSubtitle.textContent = 'Enter your credentials to access your personalized interaction hub and history.';
        }

        // Hide register-only fields
        if (this.els.confirmPasswordGroup) this.els.confirmPasswordGroup.hidden = true;
        if (this.els.demographicsGroup) this.els.demographicsGroup.hidden = true;

        // Button labels
        if (this.els.submitLabel) this.els.submitLabel.textContent = 'Sign In to NutriChem Hub';
        if (this.els.toggleModeBtn) this.els.toggleModeBtn.innerHTML = 'First time here? Create an account &rarr;';
      } else {
        // Tab styling
        if (this.els.tabRegister) {
          this.els.tabRegister.style.background = 'rgba(27,74,59,0.12)';
          this.els.tabRegister.style.color = 'var(--accent-primary)';
          this.els.tabRegister.style.fontWeight = '600';
        }
        if (this.els.tabLogin) {
          this.els.tabLogin.style.background = 'transparent';
          this.els.tabLogin.style.color = 'var(--text-muted)';
          this.els.tabLogin.style.fontWeight = '500';
        }

        // Titles & Subtitles
        if (this.els.authTitle) this.els.authTitle.textContent = 'Create Patient Account';
        if (this.els.authSubtitle) {
          this.els.authSubtitle.textContent = 'Set up your credentials and baseline profile once. You won\'t need to re-enter them on return.';
        }

        // Show register-only fields
        if (this.els.confirmPasswordGroup) this.els.confirmPasswordGroup.hidden = false;
        if (this.els.demographicsGroup) this.els.demographicsGroup.hidden = false;

        // Button labels
        if (this.els.submitLabel) this.els.submitLabel.textContent = 'Create Account & Enter Hub';
        if (this.els.toggleModeBtn) this.els.toggleModeBtn.innerHTML = 'Already registered? Sign In instead &rarr;';
      }
    },

    async handleAuth() {
      const username = this.els.usernameInput.value.trim();
      const password = this.els.passwordInput.value.trim();

      // 1. Validation for Username
      if (!username) {
        this.showError('Please enter a username.');
        this.els.usernameInput.focus();
        return;
      }
      if (username.length < 3 || username.length > 30) {
        this.showError('Username must be between 3 and 30 characters.');
        this.els.usernameInput.focus();
        return;
      }

      // 2. Validation for Password
      if (!password) {
        this.showError('Please enter a password.');
        this.els.passwordInput.focus();
        return;
      }
      if (password.length < 6) {
        this.showError('Password must be at least 6 characters long.');
        this.els.passwordInput.focus();
        return;
      }

      this.els.errorMsg.hidden = true;

      // -------------------------------------------------------------
      // CASE A: RETURNING USER LOGIN
      // -------------------------------------------------------------
      if (this.mode === 'login') {
        try {
          const resp = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
          });

          if (!resp.ok) {
            const errData = await resp.json().catch(() => ({}));
            this.showError(errData.detail || 'Invalid username or password.');
            this.els.passwordInput.focus();
            return;
          }

          const authData = await resp.json();
          if (authData.access_token) {
            localStorage.setItem('nutrichem_token', authData.access_token);
          }
          const uid = authData.user_id || 1;
          localStorage.setItem('nutrichem_user_id', String(uid));

          const p = authData.profile || {};
          this.profile = {
            id: uid,
            name: p.name || p.username || username,
            username: p.username || username,
            age: p.age,
            gender: p.gender
          };

          this.enterDashboard();
        } catch (err) {
          this.showError('Authentication server unreachable. Please verify network connection.');
        }
        return;
      }

      // -------------------------------------------------------------
      // CASE B: FIRST TIME USER REGISTRATION
      // -------------------------------------------------------------
      const confirmPassword = this.els.confirmPasswordInput.value.trim();
      const ageRaw = this.els.ageInput.value.trim();
      const age = Number(ageRaw);
      const gender = this.els.genderInput.value.trim();

      if (password !== confirmPassword) {
        this.showError('Passwords do not match. Please verify both password fields.');
        this.els.confirmPasswordInput.focus();
        return;
      }
      if (!ageRaw || Number.isNaN(age) || age < 12 || age > 120) {
        this.showError('Please enter an age between 12 and 120.');
        this.els.ageInput.focus();
        return;
      }
      if (!gender) {
        this.showError('Please select your gender.');
        this.els.genderInput.focus();
        return;
      }

      try {
        const resp = await fetch('/api/auth/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username,
            password,
            age: Math.round(age),
            gender
          })
        });

        if (!resp.ok) {
          const errData = await resp.json().catch(() => ({}));
          // If username already exists, display exact prompt message
          if (resp.status === 400 && errData.detail && errData.detail.includes('already exists')) {
            this.showError('Username already exists. Please login instead.');
          } else {
            this.showError(errData.detail || 'Registration failed. Please check your inputs.');
          }
          return;
        }

        const authData = await resp.json();
        if (authData.access_token) {
          localStorage.setItem('nutrichem_token', authData.access_token);
        }
        const uid = authData.user_id || 1;
        localStorage.setItem('nutrichem_user_id', String(uid));

        const p = authData.profile || {};
        this.profile = {
          id: uid,
          name: p.name || p.username || username,
          username: p.username || username,
          age: Math.round(age),
          gender
        };

        this.enterDashboard();
      } catch (err) {
        this.showError('Registration server error. Please try again.');
      }
    },

    enterDashboard() {
      const uid = (this.profile && this.profile.id) || 1;
      const uname = (this.profile && (this.profile.name || this.profile.username)) || 'Patient';
      const age = (this.profile && this.profile.age) ? `${this.profile.age}Y` : 'AGE N/A';
      const gender = (this.profile && this.profile.gender) ? this.profile.gender.toUpperCase() : 'PROFILE SET';

      const chipText = `USER: ${uname.toUpperCase()} • ${age} • ${gender}`;
      if (this.els.patientChip) this.els.patientChip.textContent = chipText;
      const explorerChip = document.getElementById('explorer-patient-chip');
      if (explorerChip) explorerChip.textContent = chipText;

      if (this.els.landingScreen) this.els.landingScreen.hidden = true;
      if (this.els.authScreen) this.els.authScreen.hidden = true;
      if (this.els.appShell) this.els.appShell.hidden = false;

      DashboardUI.switchView('analyzer');
      DashboardUI.resetToInitialState();
      DashboardUI.loadHistoryFromBackend(uid);
      DashboardUI.renderAnalytics();
      AIPharmacistController.renderInitialGreeting();
    },

    logout() {
      WebcamController.stop();
      DashboardUI.resetToInitialState();
      DashboardUI.clearHistory();
      AIPharmacistController.close();
      this.profile = null;
      localStorage.removeItem('nutrichem_token');
      localStorage.removeItem('nutrichem_user_id');
      try { fetch('/api/auth/logout', { method: 'POST' }).catch(() => {}); } catch (_) {}
      this.els.form.reset();
      this.els.errorMsg.hidden = true;
      this.els.appShell.hidden = true;
      this.switchMode('login');
      if (this.els.landingScreen) {
        this.els.landingScreen.hidden = false;
        this.els.authScreen.hidden = true;
      } else {
        this.els.authScreen.hidden = false;
        this.els.usernameInput.focus();
      }
    },

    showError(msg) {
      this.els.errorMsg.textContent = msg;
      this.els.errorMsg.hidden = false;
    },

    getPatientContextNote(result) {
      if (!this.profile) return '';
      const { name, age, gender } = this.profile;
      let ageNote = 'Standard adult pharmacokinetic clearance profile applied.';
      if (age && age >= 65) {
        ageNote = `Age ${age} adjustment: monitor closely for altered hepatic CYP450 / renal clearance and heightened sensitivity.`;
      } else if (age && age < 18) {
        ageNote = `Pediatric profile (Age ${age}): confirm weight-adjusted dosing and dietary restrictions with a clinician.`;
      }
      return `Patient Context (${name}, ${age || 'N/A'}y, ${gender || 'N/A'}): ${ageNote}`;
    }
  };

  /* ------------------------------------------------------------------------
     8. Dashboard UI & Progressive Disclosure Controller
     ------------------------------------------------------------------------ */
  const DashboardUI = {
    activeMode: 'text', // 'text' | 'webcam'
    history: [],
    cabinet: {
      drugs: ['Atorvastatin', 'Warfarin', 'Ciprofloxacin', 'Ferrous Sulfate'],
      foods: ['Grapefruit Juice', 'Spinach', 'Whole Milk', 'Gala Apples', 'Sweet Navel Oranges']
    },

    els: {
      mainContent: document.getElementById('main-content'),
      viewAnalyzer: document.getElementById('view-analyzer'),
      viewExplorer: document.getElementById('view-explorer'),
      form: document.getElementById('interaction-form'),
      textPane: document.getElementById('text-input-pane'),
      webcamPane: document.getElementById('webcam-input-pane'),
      modeTextBtn: document.getElementById('mode-text-btn'),
      modeWebcamBtn: document.getElementById('mode-webcam-btn'),
      openWebcamInline: document.getElementById('open-webcam-inline'),
      drugInput: document.getElementById('drug-input'),
      foodInput: document.getElementById('food-input'),
      webcamDrugInput: document.getElementById('webcam-drug-input'),
      webcamFoodInput: document.getElementById('webcam-food-input'),
      chkTablet: document.getElementById('chk-tablet'),
      chkFood: document.getElementById('chk-food'),
      formErrorMsg: document.getElementById('form-error-msg'),
      footerNote: document.getElementById('footer-meta-note'),
      resetBtn: document.getElementById('reset-analysis-btn'),
      resultsSection: document.getElementById('results-section'),
      navBrandBtn: document.getElementById('nav-brand-btn'),
      navAnalyzerBtn: document.getElementById('nav-analyzer-btn'),
      navExplorerBtn: document.getElementById('nav-explorer-btn'),
      navHomeBtn: null,
      navCabinetBtn: null,
      navHistoryBtn: document.getElementById('nav-history-btn'),
      navAnalyticsBtn: document.getElementById('nav-analytics-btn'),
      navDocsBtn: document.getElementById('nav-docs-btn'),
      navLogoutBtn: document.getElementById('nav-logout-btn'),
      drawerBackdrop: document.getElementById('drawer-backdrop'),
      drawerCabinet: document.getElementById('drawer-cabinet'),
      drawerHistory: document.getElementById('drawer-history'),
      drawerAnalytics: document.getElementById('drawer-analytics'),
      drawerDocs: document.getElementById('drawer-docs'),
      cabinetAddInput: document.getElementById('cabinet-add-input'),
      cabinetTypeSelect: document.getElementById('cabinet-type-select'),
      cabinetAddBtn: document.getElementById('cabinet-add-btn'),
      cabinetDrugsList: document.getElementById('cabinet-drugs-list'),
      cabinetFoodsList: document.getElementById('cabinet-foods-list'),
      analyticsSummaryGrid: document.getElementById('analytics-summary-grid'),
      historyList: document.getElementById('history-list'),
      emptyHistoryNote: document.getElementById('empty-history-note')
    },

    init() {
      try { localStorage.removeItem('nutrichem_theme'); } catch (_) {}
      this.els.navHomeBtn = this.els.navAnalyzerBtn;
      this.els.navCabinetBtn = this.els.navExplorerBtn;
      AuthController.init();
      DrugExplorerController.init();
      AIPharmacistController.init();
      this.bindEvents();
      this.renderCabinet();
      this.renderAnalytics();
      this.updateChecklist();

      // Priority 2 & 3: Hydrate persistent history & analytics across refreshes
      const savedUid = localStorage.getItem('nutrichem_user_id');
      if (savedUid) {
        this.loadHistoryFromBackend(Number(savedUid));
      }
    },

    bindEvents() {
      // Mode switching
      this.els.modeTextBtn.addEventListener('click', () => this.switchMode('text'));
      this.els.modeWebcamBtn.addEventListener('click', () => this.switchMode('webcam'));
      this.els.openWebcamInline.addEventListener('click', () => this.switchMode('webcam'));

      // Bidirectional sync between Text inputs and Hybrid Webcam inputs
      this.els.drugInput.addEventListener('input', (e) => {
        this.els.webcamDrugInput.value = e.target.value;
        this.clearError();
        this.updateChecklist();
      });

      this.els.webcamDrugInput.addEventListener('input', (e) => {
        this.els.drugInput.value = e.target.value;
        this.clearError();
        this.updateChecklist();
      });

      this.els.foodInput.addEventListener('input', (e) => {
        this.els.webcamFoodInput.value = e.target.value;
        this.clearError();
        this.updateChecklist();
      });

      this.els.webcamFoodInput.addEventListener('input', (e) => {
        this.els.foodInput.value = e.target.value;
        this.clearError();
        this.updateChecklist();
      });

      // Quick suggestion chips
      document.querySelectorAll('.quick-chip').forEach((chip) => {
        chip.addEventListener('click', () => {
          const target = chip.dataset.target;
          const val = chip.dataset.value;
          if (target === 'drug') {
            this.syncDrugInputs(val);
          } else {
            this.syncFoodInputs(val);
          }
          this.clearError();
        });
      });

      // Webcam & Real OCR controls
      const snapBtn = document.getElementById('snap-photo-btn');
      if (snapBtn) {
        snapBtn.addEventListener('click', () => {
          WebcamController.snapPhoto();
        });
      }

      const retakeBtn = document.getElementById('retake-photo-btn');
      if (retakeBtn) {
        retakeBtn.addEventListener('click', () => {
          WebcamController.retake();
        });
      }

      const ocrConfirmBtn = document.getElementById('ocr-confirm-btn');
      if (ocrConfirmBtn) {
        ocrConfirmBtn.addEventListener('click', () => {
          WebcamController.confirmDetectedDrug();
        });
      }

      const ocrScanAgainBtn = document.getElementById('ocr-scan-again-btn');
      if (ocrScanAgainBtn) {
        ocrScanAgainBtn.addEventListener('click', () => {
          WebcamController.retake();
        });
      }

      const ocrErrorRetryBtn = document.getElementById('ocr-error-retry-btn');
      if (ocrErrorRetryBtn) {
        ocrErrorRetryBtn.addEventListener('click', () => {
          WebcamController.retake();
        });
      }

      ['tablet-file-input', 'tablet-file-input-bar'].forEach((id) => {
        const input = document.getElementById(id);
        if (input) {
          input.addEventListener('change', (e) => {
            if (e.target.files && e.target.files[0]) {
              WebcamController.handleImageUpload(e.target.files[0]);
              e.target.value = '';
            }
          });
        }
      });

      // Form Submission -> Dynamic Results Generation
      this.els.form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.handleAnalyze();
      });

      // Clear / Reset to Progressive Disclosure Initial State
      this.els.resetBtn.addEventListener('click', () => this.resetToInitialState());
      this.els.navBrandBtn.addEventListener('click', () => {
        this.switchView('analyzer');
        this.resetToInitialState();
      });

      // Sidebar Navigation
      this.els.navAnalyzerBtn.addEventListener('click', () => this.switchView('analyzer'));
      this.els.navExplorerBtn.addEventListener('click', () => this.switchView('explorer'));
      this.els.navHistoryBtn.addEventListener('click', () => this.openDrawer('history'));
      this.els.navAnalyticsBtn.addEventListener('click', () => this.openDrawer('analytics'));
      this.els.navDocsBtn.addEventListener('click', () => this.openDrawer('docs'));
      this.els.navLogoutBtn.addEventListener('click', () => AuthController.logout());

      this.els.drawerBackdrop.addEventListener('click', () => this.closeDrawers());
      document.querySelectorAll('[data-close-drawer]').forEach((btn) => {
        btn.addEventListener('click', () => this.closeDrawers());
      });

      // Cabinet Add action
      this.els.cabinetAddBtn.addEventListener('click', () => this.addCabinetItem());
      this.els.cabinetAddInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.addCabinetItem();
        }
      });

      // Benchmark & Session History items delegation
      const drawerHistory = document.getElementById('drawer-history');
      if (drawerHistory) {
        drawerHistory.addEventListener('click', (e) => {
          const item = e.target.closest('.benchmark-item');
          if (!item) return;
          const drug = item.dataset.drug || item.dataset.histDrug;
          const food = item.dataset.food || item.dataset.histFood;
          if (drug && food) {
            this.syncDrugInputs(drug);
            this.syncFoodInputs(food);
            this.closeDrawers();
            this.handleAnalyze();
          }
        });
      }
    },

    syncDrugInputs(val) {
      this.els.drugInput.value = val;
      this.els.webcamDrugInput.value = val;
      this.updateChecklist();
    },

    syncFoodInputs(val) {
      this.els.foodInput.value = val;
      this.els.webcamFoodInput.value = val;
      this.updateChecklist();
    },

    updateChecklist() {
      const hasDrug = Boolean((this.els.drugInput.value || this.els.webcamDrugInput.value).trim());
      const hasFood = Boolean((this.els.foodInput.value || this.els.webcamFoodInput.value).trim());
      this.els.chkTablet.classList.toggle('is-ready', hasDrug);
      this.els.chkFood.classList.toggle('is-ready', hasFood);
    },

    switchMode(mode) {
      this.activeMode = mode;
      const isWebcam = mode === 'webcam';

      this.els.modeTextBtn.classList.toggle('is-active', !isWebcam);
      this.els.modeTextBtn.setAttribute('aria-selected', String(!isWebcam));
      this.els.modeWebcamBtn.classList.toggle('is-active', isWebcam);
      this.els.modeWebcamBtn.setAttribute('aria-selected', String(isWebcam));

      this.els.textPane.hidden = isWebcam;
      this.els.webcamPane.hidden = !isWebcam;

      if (isWebcam) {
        WebcamController.start();
        setTimeout(() => {
          if (!this.els.webcamFoodInput.value) {
            this.els.webcamFoodInput.focus();
          }
        }, 120);
      } else {
        WebcamController.stop();
      }
      this.clearError();
    },

    switchView(viewName) {
      this.closeDrawers();
      const isAnalyzer = viewName === 'analyzer';
      if (this.els.viewAnalyzer) {
        this.els.viewAnalyzer.hidden = !isAnalyzer;
        this.els.viewAnalyzer.classList.toggle('is-active', isAnalyzer);
      }
      if (this.els.viewExplorer) {
        this.els.viewExplorer.hidden = isAnalyzer;
        this.els.viewExplorer.classList.toggle('is-active', !isAnalyzer);
      }
      this.setSidebarActive(isAnalyzer ? this.els.navAnalyzerBtn : this.els.navExplorerBtn);
      if (!isAnalyzer) {
        this.els.mainContent.classList.remove('is-initial');
        if (!DrugExplorerController.explorerData || !DrugExplorerController.explorerData.interactions || !DrugExplorerController.explorerData.interactions.length) {
          DrugExplorerController.setEntity(DrugExplorerController.selectedEntity || 'Atorvastatin');
        } else {
          DrugExplorerController.render();
        }
      } else if (this.els.resultsSection.hidden) {
        this.els.mainContent.classList.add('is-initial');
      }
    },

    setSidebarActive(activeEl) {
      [
        this.els.navAnalyzerBtn,
        this.els.navExplorerBtn,
        this.els.navHomeBtn,
        this.els.navCabinetBtn,
        this.els.navHistoryBtn,
        this.els.navAnalyticsBtn,
        this.els.navDocsBtn
      ].forEach((b) => {
        if (b) b.classList.toggle('is-active', b === activeEl);
      });
    },

    showError(msg) {
      this.els.formErrorMsg.textContent = msg;
      this.els.formErrorMsg.hidden = false;
      this.els.footerNote.hidden = true;
    },

    clearError() {
      this.els.formErrorMsg.hidden = true;
      this.els.footerNote.hidden = false;
    },

    handleAnalyze() {
      const drug = (this.activeMode === 'webcam' ? this.els.webcamDrugInput.value : this.els.drugInput.value).trim();
      const food = (this.activeMode === 'webcam' ? this.els.webcamFoodInput.value : this.els.foodInput.value).trim();

      if (!drug && !food) {
        this.showError('Please enter or capture a Drug and enter a Food / Beverage Item.');
        return;
      }
      if (!drug) {
        this.showError(
          this.activeMode === 'webcam'
            ? 'Please snap or upload a medication photo, confirm the detected drug, or enter the drug name.'
            : 'Please enter a Drug / Medication name.'
        );
        return;
      }
      if (!food) {
        this.showError('Please enter a Food / Beverage Item to evaluate the interaction.');
        (this.activeMode === 'webcam' ? this.els.webcamFoodInput : this.els.foodInput).focus();
        return;
      }

      this.clearError();
      this.executeAnalyze(drug, food);
    },

    async executeAnalyze(drug, food) {
      const analyzeBtn = document.getElementById('analyze-btn');
      if (analyzeBtn) {
        analyzeBtn.disabled = true;
        analyzeBtn.style.opacity = '0.75';
      }

      let analysis = null;
      try {
        const resp = await fetch('/api/predict', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ drug_name: drug, food_name: food })
        });
        if (resp.ok) {
          analysis = await resp.json();
        } else if (resp.status === 400 || resp.status === 422) {
          const errData = await resp.json().catch(() => ({}));
          this.showError(errData.detail || 'Please enter a valid medication and food name.');
          return;
        } else {
          console.warn('Backend prediction returned status:', resp.status);
        }
      } catch (err) {
        console.warn('Backend /api/predict unreachable, falling back to local engine:', err);
      } finally {
        if (analyzeBtn) {
          analyzeBtn.disabled = false;
          analyzeBtn.style.opacity = '';
        }
      }

      // Offline / fallback resolution if backend returned error or is offline
      if (!analysis) {
        analysis = PharmacologyEngine.analyze(drug, food);
      }

      this.renderResults(analysis);
      this.recordHistory(analysis);
    },

    renderResults(result) {
      this.els.mainContent.classList.remove('is-initial');
      this.els.resetBtn.hidden = false;

      const drugSvg = MolecularRenderer.renderSVG(result.drugMolecule, result.risk, result.drugAttScale, 'drug');
      const foodSvg = MolecularRenderer.renderSVG(result.foodMolecule, result.risk, result.foodAttScale, 'food');
      const statusClass = `is-${result.risk}`;
      const bridgeBadge = result.risk === 'unsafe' ? '✕' : result.risk === 'neutral' ? '~' : '✓';
      const patientNote = AuthController.getPatientContextNote(result);

      const pathwayChips = result.pathways
        .map((p) => `<span class="pathway-tag">${MolecularRenderer.escapeAttr(p)}</span>`)
        .join('');

      const isSafePairing = result.risk === 'safe' || (result.alternatives && result.alternatives.some(a => (a.name || '').toLowerCase().includes('no safer alternative')));

      let altCards = '';
      if (isSafePairing) {
        altCards = `
          <div class="alt-safe-banner" style="grid-column: 1 / -1; background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.28); border-radius: 12px; padding: 20px 24px; display: flex; align-items: flex-start; gap: 16px;">
            <div style="width: 36px; height: 36px; border-radius: 50%; background: var(--risk-safe); color: #fff; display: flex; align-items: center; justify-content: center; flex-shrink: 0; font-weight: bold; font-size: 1.1rem;">✓</div>
            <div>
              <h3 style="margin: 0 0 6px 0; font-size: 1.05rem; font-weight: 700; color: var(--risk-safe);">No safer alternatives required</h3>
              <p style="margin: 0; font-size: 0.92rem; color: var(--text-secondary); line-height: 1.5;">${MolecularRenderer.escapeAttr(result.foodName)} is already considered safe to consume with ${MolecularRenderer.escapeAttr(result.drugName)}. No dietary substitution is needed.</p>
            </div>
          </div>
        `;
      } else {
        const filteredAlts = (result.alternatives || []).filter(
          (alt) => alt.name && alt.name.trim().toLowerCase() !== result.foodName.trim().toLowerCase()
        );
        altCards = filteredAlts
          .map((alt) => {
            return `
            <article class="alt-item-card">
              <div class="alt-top-row">
                <span class="alt-safe-badge">SAFE ALTERNATIVE</span>
              </div>
              <h3 class="alt-name">${MolecularRenderer.escapeAttr(alt.name)}</h3>
              <div class="alt-bioactive">${MolecularRenderer.escapeAttr(alt.bioactive)}</div>
              <p class="alt-reason">${MolecularRenderer.escapeAttr(alt.reason)}</p>
              <button
                type="button"
                class="alt-test-btn"
                data-alt-food="${MolecularRenderer.escapeAttr(alt.name)}"
              >
                Test with ${MolecularRenderer.escapeAttr(result.drugName)}
              </button>
            </article>
          `;
          })
          .join('');
      }

      const resultsHTML = `
        <!-- 1. 3-State Speedometer Gauge Card -->
        <article class="card result-card card-gauge">
          ${GaugeController.renderMarkup(result)}
        </article>

        <!-- 2. Pharmacological Summary Card -->
        <article class="card result-card card-summary">
          <div class="card-head">
            <div>
              <span class="eyebrow-tag">MECHANISTIC EXPLANATION</span>
              <h2 class="card-title">Pharmacological Summary</h2>
            </div>
            <span class="pair-subtitle">${MolecularRenderer.escapeAttr(result.drugName)} + ${MolecularRenderer.escapeAttr(result.foodName)}</span>
          </div>

          <p class="mechanism-prose">${MolecularRenderer.escapeAttr(result.summary)}</p>

          ${patientNote ? `<p class="patient-context-note">${MolecularRenderer.escapeAttr(patientNote)}</p>` : ''}

          <div class="pathway-tags">${pathwayChips}</div>

          <div class="clinical-guidance-box ${statusClass}">
            <span class="clinical-guidance-label">Clinical Recommendation</span>
            <p>${MolecularRenderer.escapeAttr(result.guidance)}</p>
          </div>
        </article>

        <!-- 3. Molecular Attention Heatmap Card -->
        <article class="card result-card card-heatmap">
          <div class="card-head">
            <div>
              <span class="eyebrow-tag">GRAPH ATTENTION XAI • 2D STRUCTURES</span>
              <h2 class="card-title">Molecular Attention Heatmap</h2>
            </div>
            <div class="heatmap-header-controls">
              <div class="attention-legend">
                <span>α 0.0</span>
                <span class="legend-gradient ${statusClass}" aria-hidden="true"></span>
                <span>α 1.0</span>
              </div>
              <button type="button" class="heatmap-toggle-btn" id="toggle-attention-btn" aria-pressed="true">
                Hide Attention Overlay
              </button>
            </div>
          </div>

          <div class="molecules-comparison-grid">
            <!-- Drug Structure -->
            <div class="molecule-panel">
              <div class="molecule-panel-head">
                <span class="molecule-role">${result.drugMolecule ? MolecularRenderer.escapeAttr(result.drugMolecule.roleLabel || 'DRUG') : 'DRUG'}</span>
                ${result.drugMolecule && result.drugMolecule.available !== false && result.drugMolecule.formula && result.drugMolecule.formula !== 'Unavailable' ? `<span class="molecule-formula">${MolecularRenderer.escapeAttr(result.drugMolecule.formula)}</span>` : ''}
              </div>
              <h3 class="molecule-name">${result.drugMolecule ? MolecularRenderer.escapeAttr(result.drugMolecule.name || '') : ''}</h3>
              <div class="molecule-svg-wrap" data-panel="drug">
                ${drugSvg.svg}
              </div>
              <div class="molecule-hotspot-note" id="note-drug">${MolecularRenderer.escapeAttr(drugSvg.defaultNote)}</div>
            </div>

            <!-- Interaction Bridge -->
            <div class="interaction-bridge" aria-hidden="true">
              <div class="bridge-node ${statusClass}">${bridgeBadge}</div>
              <span class="bridge-label">${MolecularRenderer.escapeAttr(result.bridgeLabel)}</span>
            </div>

            <!-- Food Bioactive Structure -->
            <div class="molecule-panel">
              <div class="molecule-panel-head">
                <span class="molecule-role">${result.foodMolecule ? MolecularRenderer.escapeAttr(result.foodMolecule.roleLabel || 'FOOD BIOACTIVE') : 'FOOD BIOACTIVE'}</span>
                ${result.foodMolecule && result.foodMolecule.available !== false && result.foodMolecule.formula && result.foodMolecule.formula !== 'Unavailable' ? `<span class="molecule-formula">${MolecularRenderer.escapeAttr(result.foodMolecule.formula)}</span>` : ''}
              </div>
              <h3 class="molecule-name">${result.foodMolecule ? MolecularRenderer.escapeAttr(result.foodMolecule.name || '') : ''}</h3>
              <div class="molecule-svg-wrap" data-panel="food">
                ${foodSvg.svg}
              </div>
              <div class="molecule-hotspot-note" id="note-food">${MolecularRenderer.escapeAttr(foodSvg.defaultNote)}</div>
            </div>
          </div>
        </article>

        <!-- 4. Safe Alternatives Grid Card -->
        <article class="card result-card card-alternatives">
          <div class="card-head">
            <div>
              <span class="eyebrow-tag">DIETARY SUBSTITUTIONS</span>
              <h2 class="card-title">Safe Alternatives Grid</h2>
            </div>
            <span class="mono-hint">CLICK ANY ITEM TO TEST COMPATIBILITY</span>
          </div>

          <div class="alternatives-grid">
            ${altCards}
          </div>
        </article>
      `;

      this.els.resultsSection.innerHTML = resultsHTML;
      this.els.resultsSection.hidden = false;

      GaugeController.animateNeedle(result.risk);
      this.bindResultInteractions(result);

      setTimeout(() => {
        this.els.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }, 90);
    },

    bindResultInteractions(result) {
      const toggleBtn = document.getElementById('toggle-attention-btn');
      if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
          const svgs = this.els.resultsSection.querySelectorAll('.molecule-svg');
          const currentlyPressed = toggleBtn.getAttribute('aria-pressed') === 'true';
          const next = !currentlyPressed;
          toggleBtn.setAttribute('aria-pressed', String(next));
          toggleBtn.textContent = next ? 'Hide Attention Overlay' : 'Show Attention Overlay';
          svgs.forEach((svg) => svg.classList.toggle('hide-heatmap', !next));
        });
      }

      this.els.resultsSection.querySelectorAll('.molecule-svg-wrap').forEach((wrap) => {
        const panel = wrap.dataset.panel;
        const noteEl = document.getElementById(`note-${panel}`);
        wrap.querySelectorAll('.atom-hotspot').forEach((hotspot) => {
          const activate = () => {
            wrap.querySelectorAll('.atom-hotspot').forEach((h) => h.classList.remove('is-selected'));
            hotspot.classList.add('is-selected');
            noteEl.textContent = `α = ${hotspot.dataset.weight} — ${hotspot.dataset.note}`;
          };
          hotspot.addEventListener('mouseenter', activate);
          hotspot.addEventListener('click', activate);
          hotspot.addEventListener('focus', activate);
        });
      });

      this.els.resultsSection.querySelectorAll('.alt-test-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          const altFood = btn.dataset.altFood;
          this.syncDrugInputs(result.drugName);
          this.syncFoodInputs(altFood);
          this.handleAnalyze();
          window.scrollTo({ top: 0, behavior: 'smooth' });
        });
      });
    },

    resetToInitialState() {
      this.closeDrawers();
      this.els.resultsSection.hidden = true;
      this.els.resultsSection.innerHTML = '';
      this.els.mainContent.classList.add('is-initial');
      this.els.resetBtn.hidden = true;
      this.syncDrugInputs('');
      this.syncFoodInputs('');
      this.clearError();
      this.switchMode('text');
      if (this.els.viewAnalyzer) {
        this.els.viewAnalyzer.hidden = false;
        this.els.viewAnalyzer.classList.add('is-active');
      }
      if (this.els.viewExplorer) {
        this.els.viewExplorer.hidden = true;
        this.els.viewExplorer.classList.remove('is-active');
      }
      this.setSidebarActive(this.els.navAnalyzerBtn);
    },

    clearHistory() {
      this.history = [];
      this.els.historyList.innerHTML = '';
      this.els.emptyHistoryNote.hidden = false;
      this.renderAnalytics();
    },

    async loadHistoryFromBackend(userId) {
      const uid = userId || Number(localStorage.getItem('nutrichem_user_id')) || 1;
      try {
        const resp = await fetch(`/api/history/${uid}`);
        if (resp.ok) {
          const data = await resp.json();
          if (data.history && data.history.length > 0) {
            this.history = data.history.map((item) => ({
              drug: item.drug,
              food: item.food,
              risk: item.risk,
              verdict: item.verdict,
              key: `${item.drug}|${item.food}`
            })).slice(0, 15);
            this.renderHistoryList();
            this.renderAnalytics();
          }
        }
      } catch (err) {
        console.warn('Backend history load note:', err);
      }
    },

    renderHistoryList() {
      this.els.emptyHistoryNote.hidden = this.history.length > 0;
      this.els.historyList.innerHTML = this.history
        .map(
          (item) => `
          <button type="button" class="benchmark-item" data-drug="${MolecularRenderer.escapeAttr(item.drug)}" data-food="${MolecularRenderer.escapeAttr(item.food)}" data-hist-drug="${MolecularRenderer.escapeAttr(item.drug)}" data-hist-food="${MolecularRenderer.escapeAttr(item.food)}">
            <span class="risk-dot is-${item.risk}"></span>
            <div>
              <strong>${MolecularRenderer.escapeAttr(item.drug)} + ${MolecularRenderer.escapeAttr(item.food)}</strong>
              <span class="mono-hint">${MolecularRenderer.escapeAttr(item.verdict.toUpperCase())}</span>
            </div>
          </button>
        `
        )
        .join('');

      this.els.historyList.querySelectorAll('.benchmark-item').forEach((btn) => {
        btn.addEventListener('click', () => {
          this.syncDrugInputs(btn.dataset.drug || btn.dataset.histDrug);
          this.syncFoodInputs(btn.dataset.food || btn.dataset.histFood);
          this.closeDrawers();
          this.handleAnalyze();
        });
      });
    },

    recordHistory(result) {
      const key = `${result.drugName}|${result.foodName}`;
      this.history = [
        { drug: result.drugName, food: result.foodName, risk: result.risk, verdict: result.verdict, key },
        ...this.history.filter((item) => item.key !== key)
      ].slice(0, 15);

      this.renderHistoryList();

      // Persist to backend
      const uid = Number(localStorage.getItem('nutrichem_user_id')) || (AuthController.profile && AuthController.profile.id) || 1;
      fetch('/api/history/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: uid,
          drug_name: result.drugName,
          food_name: result.foodName,
          prediction_category: result.risk,
          score: parseFloat(result.confidence) || 95.0,
          colour: result.risk === 'unsafe' ? 'red' : result.risk === 'safe' ? 'green' : 'yellow',
          explanation_summary: result.verdict || result.summary
        })
      }).catch((err) => console.warn('History persistence note:', err));

      this.renderAnalytics();
    },

    addCabinetItem() {
      const val = this.els.cabinetAddInput.value.trim();
      const type = this.els.cabinetTypeSelect.value;
      if (!val) return;
      const list = type === 'drug' ? this.cabinet.drugs : this.cabinet.foods;
      if (!list.some((item) => item.toLowerCase() === val.toLowerCase())) {
        list.push(val);
      }
      this.els.cabinetAddInput.value = '';
      this.renderCabinet();
    },

    renderCabinet() {
      const buildPills = (items, type) =>
        items
          .map(
            (name, idx) => `
            <span class="cabinet-pill">
              <button type="button" class="cabinet-pill-use" data-cab-type="${type}" data-cab-val="${MolecularRenderer.escapeAttr(name)}">
                ${MolecularRenderer.escapeAttr(name)}
              </button>
              <button type="button" class="cabinet-pill-del" data-cab-del="${type}" data-cab-idx="${idx}" aria-label="Remove ${MolecularRenderer.escapeAttr(name)}">&times;</button>
            </span>
          `
          )
          .join('');

      this.els.cabinetDrugsList.innerHTML = buildPills(this.cabinet.drugs, 'drug');
      this.els.cabinetFoodsList.innerHTML = buildPills(this.cabinet.foods, 'food');

      this.els.drawerCabinet.querySelectorAll('.cabinet-pill-use').forEach((btn) => {
        btn.addEventListener('click', () => {
          if (btn.dataset.cabType === 'drug') {
            this.syncDrugInputs(btn.dataset.cabVal);
          } else {
            this.syncFoodInputs(btn.dataset.cabVal);
          }
          this.closeDrawers();
        });
      });

      this.els.drawerCabinet.querySelectorAll('.cabinet-pill-del').forEach((btn) => {
        btn.addEventListener('click', () => {
          const arr = btn.dataset.cabDel === 'drug' ? this.cabinet.drugs : this.cabinet.foods;
          arr.splice(Number(btn.dataset.cabIdx), 1);
          this.renderCabinet();
        });
      });
    },

    async renderAnalytics() {
      const uid = Number(localStorage.getItem('nutrichem_user_id')) || (AuthController.profile && AuthController.profile.id) || 1;
      let total = this.history.length;
      let unsafeCount = this.history.filter((h) => h.risk === 'unsafe').length;
      let neutralCount = this.history.filter((h) => h.risk === 'neutral').length;
      let safeCount = this.history.filter((h) => h.risk === 'safe').length;

      // Query database for persistent historical statistics
      try {
        const resp = await fetch(`/api/analytics/${uid}`);
        if (resp.ok) {
          const data = await resp.json();
          if (data.total_analyses > 0) {
            total = data.total_analyses;
            unsafeCount = data.unsafe_count;
            neutralCount = data.neutral_count;
            safeCount = data.safe_count;
          }
        }
      } catch (err) {
        console.warn('Analytics backend fetch note:', err);
      }

      const uPct = total ? Math.round((unsafeCount / total) * 100) : 0;
      const nPct = total ? Math.round((neutralCount / total) * 100) : 0;
      const sPct = total ? Math.max(0, 100 - uPct - nPct) : 0;
      const p = AuthController.profile;

      this.els.analyticsSummaryGrid.innerHTML = `
        <div class="analytics-stat-row">
          <div class="analytics-stat-card">
            <span class="stat-num" style="color:var(--risk-unsafe)">${unsafeCount}</span>
            <span class="stat-lbl">UNSAFE</span>
          </div>
          <div class="analytics-stat-card">
            <span class="stat-num" style="color:var(--risk-neutral)">${neutralCount}</span>
            <span class="stat-lbl">NEUTRAL</span>
          </div>
          <div class="analytics-stat-card">
            <span class="stat-num" style="color:var(--risk-safe)">${safeCount}</span>
            <span class="stat-lbl">SAFE</span>
          </div>
        </div>

        <div class="analytics-bar-card">
          <h3>Database Risk Distribution (${total} ${total === 1 ? 'Check' : 'Checks'})</h3>
          <div class="analytics-bar-track" role="img" aria-label="Risk distribution bar">
            ${total
          ? `
                  <div class="bar-seg-unsafe" style="width:${uPct}%"></div>
                  <div class="bar-seg-neutral" style="width:${nPct}%"></div>
                  <div class="bar-seg-safe" style="width:${sPct}%"></div>
                `
          : '<div style="width:100%;opacity:0.25;background:var(--border-strong)"></div>'
        }
          </div>
          <div class="analytics-legend">
            <span>Unsafe ${uPct}%</span>
            <span>Neutral ${nPct}%</span>
            <span>Safe ${sPct}%</span>
          </div>
        </div>

        <div class="analytics-bar-card">
          <h3>Active Patient Telemetry</h3>
          <p class="drawer-intro">
            ${p
          ? `${MolecularRenderer.escapeAttr(p.name)} • Age ${p.age} • ${MolecularRenderer.escapeAttr(p.gender)}. Verified clinical database records active.`
          : 'Sign in via Profile Setup to track patient history and risk telemetry.'
        }
          </p>
        </div>
      `;
    },

    openDrawer(kind) {
      this.closeDrawers();
      this.els.drawerBackdrop.hidden = false;
      if (kind === 'cabinet') {
        this.els.drawerCabinet.hidden = false;
        this.setSidebarActive(this.els.navCabinetBtn);
      } else if (kind === 'history') {
        this.loadHistoryFromBackend();
        this.renderHistoryList();
        this.els.drawerHistory.hidden = false;
        this.setSidebarActive(this.els.navHistoryBtn);
      } else if (kind === 'analytics') {
        this.renderAnalytics();
        this.els.drawerAnalytics.hidden = false;
        this.setSidebarActive(this.els.navAnalyticsBtn);
      } else {
        this.els.drawerDocs.hidden = false;
        this.setSidebarActive(this.els.navDocsBtn);
      }
    },

    closeDrawers() {
      this.els.drawerBackdrop.hidden = true;
      this.els.drawerCabinet.hidden = true;
      this.els.drawerHistory.hidden = true;
      this.els.drawerAnalytics.hidden = true;
      this.els.drawerDocs.hidden = true;
      const isExplorer = this.els.viewExplorer && !this.els.viewExplorer.hidden;
      this.setSidebarActive(isExplorer ? this.els.navExplorerBtn : this.els.navAnalyzerBtn);
    }
  };

  /* ------------------------------------------------------------------------
     9. Drug-Food Intelligence Explorer (Bidirectional Graph & SHAP Engine)
     ------------------------------------------------------------------------ */
  
  const DrugExplorerController = {
    mode: 'drug', // 'drug' | 'food'
    selectedEntity: 'Atorvastatin',
    explorerData: {},
    searchTimer: null,
    requestToken: 0,

    drugPresets: [
      'Atorvastatin', 'Warfarin', 'Ciprofloxacin', 'Ferrous Sulfate',
      'Metformin', 'Lisinopril', 'Ibuprofen', 'Levothyroxine'
    ],
    foodPresets: [
      'Grapefruit', 'Spinach', 'Whole Milk', 'Coffee',
      'Alcohol', 'Bananas', 'Aged Cheese', 'Gala Apples'
    ],

    async init() {
      const drugInput = document.getElementById('explorer-drug-input');
      const modeDrugBtn = document.getElementById('explorer-mode-drug');
      const modeFoodBtn = document.getElementById('explorer-mode-food');

      const modalClose = document.getElementById('modal-close-btn');
      const modalBackdrop = document.getElementById('explorer-detail-modal');

      if (modeDrugBtn) {
        modeDrugBtn.addEventListener('click', () => this.switchMode('drug'));
      }
      if (modeFoodBtn) {
        modeFoodBtn.addEventListener('click', () => this.switchMode('food'));
      }

      if (drugInput) {
        drugInput.addEventListener('input', (e) => {
          const query = e.target.value.trim();
          clearTimeout(this.searchTimer);
          if (query.length >= 1) {
            this.searchTimer = setTimeout(() => this.searchSuggestions(query), 200);
          }
        });
        drugInput.addEventListener('change', (e) => this.setEntity(e.target.value));
        drugInput.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            this.setEntity(drugInput.value);
          }
        });
      }

      if (modalClose) {
        modalClose.addEventListener('click', () => this.closeDetailModal());
      }
      if (modalBackdrop) {
        modalBackdrop.addEventListener('click', (e) => {
          if (e.target === modalBackdrop) this.closeDetailModal();
        });
      }

      // Delegate click on interaction cards to open the Detail Modal or Analyze in Hub
      document.getElementById('explorer-columns-grid')?.addEventListener('click', (e) => {
        const analyzeBtn = e.target.closest('.btn-analyze-hub');
        if (analyzeBtn) {
          e.stopPropagation();
          const d = analyzeBtn.dataset.drug;
          const f = analyzeBtn.dataset.food;
          DashboardUI.switchView('analyzer');
          DashboardUI.syncDrugInputs(d);
          DashboardUI.syncFoodInputs(f);
          DashboardUI.handleAnalyze();
          return;
        }

        const card = e.target.closest('.food-interaction-card');
        if (card) {
          const d = card.dataset.drug;
          const f = card.dataset.food;
          if (d && f) {
            this.openDetailModal(d, f);
          }
        }
      });

      this.renderPresetChips();
      await this.setEntity(this.selectedEntity);
    },

    switchMode(newMode) {
      if (this.mode === newMode) return;
      this.mode = newMode;

      const modeDrugBtn = document.getElementById('explorer-mode-drug');
      const modeFoodBtn = document.getElementById('explorer-mode-food');
      const searchLabel = document.getElementById('explorer-search-label');
      const searchInput = document.getElementById('explorer-drug-input');

      if (modeDrugBtn) modeDrugBtn.classList.toggle('is-active', newMode === 'drug');
      if (modeFoodBtn) modeFoodBtn.classList.toggle('is-active', newMode === 'food');

      if (newMode === 'drug') {
        if (searchLabel) searchLabel.textContent = 'Medication Profile';
        if (searchInput) {
          searchInput.placeholder = 'Search medication (e.g., Atorvastatin, Warfarin)...';
          searchInput.value = 'Atorvastatin';
        }
        this.selectedEntity = 'Atorvastatin';
      } else {
        if (searchLabel) searchLabel.textContent = 'Food & Dietary Substrate';
        if (searchInput) {
          searchInput.placeholder = 'Search food substrate (e.g., Grapefruit, Spinach, Milk)...';
          searchInput.value = 'Grapefruit';
        }
        this.selectedEntity = 'Grapefruit';
      }

      this.renderPresetChips();
      this.setEntity(this.selectedEntity);
    },

    renderPresetChips() {
      const container = document.getElementById('explorer-chips-container');
      if (!container) return;
      const list = this.mode === 'drug' ? this.drugPresets : this.foodPresets;
      container.innerHTML = list.map((item) => {
        const active = item.toLowerCase() === this.selectedEntity.toLowerCase() ? 'is-active' : '';
        return `<button type="button" class="explorer-chip ${active}" data-entity="${MolecularRenderer.escapeAttr(item)}">${MolecularRenderer.escapeAttr(item)}</button>`;
      }).join('');

      container.querySelectorAll('.explorer-chip').forEach((btn) => {
        btn.addEventListener('click', () => this.setEntity(btn.dataset.entity));
      });
    },

    async searchSuggestions(query) {
      try {
        const res = await fetch(`/api/explorer/search?q=${encodeURIComponent(query)}`);
        if (!res.ok) return;
        const payload = await res.json();
        const list = document.getElementById('explorer-drug-suggestions');
        if (!list) return;
        list.innerHTML = (payload.results || []).map((item) =>
          `<option value="${MolecularRenderer.escapeAttr(item.name)}">${MolecularRenderer.escapeAttr(item.subtitle || item.category || '')}</option>`
        ).join('');
      } catch (err) {
        console.warn('Search suggestions error:', err);
      }
    },

    async setEntity(entityName) {
      const name = (entityName || '').trim();
      if (!name) return;
      this.selectedEntity = name;
      const token = ++this.requestToken;

      const input = document.getElementById('explorer-drug-input');
      if (input && input.value.trim() !== name) input.value = name;

      const container = document.getElementById('explorer-chips-container');
      if (container) {
        container.querySelectorAll('.explorer-chip').forEach((btn) => {
          btn.classList.toggle('is-active', (btn.dataset.entity || '').toLowerCase() === name.toLowerCase());
        });
      }

      this.renderLoading();

      try {
        const endpoint = this.mode === 'drug'
          ? `/api/explorer/drug/${encodeURIComponent(name)}`
          : `/api/explorer/food/${encodeURIComponent(name)}`;

        const response = await fetch(endpoint);
        if (!response.ok) {
          const errData = await response.json().catch(() => ({}));
          throw new Error(errData.detail || `HTTP ${response.status}`);
        }
        const payload = await response.json();
        if (token !== this.requestToken) return;

        this.explorerData = payload;
        this.render();
      } catch (err) {
        if (token !== this.requestToken) return;
        console.error('Explorer query failed:', err);
        this.renderError(err.message || 'Could not retrieve interaction data.');
      }
    },

    renderLoading() {
      ['explorer-col-positive', 'explorer-col-negative', 'explorer-col-neutral'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = '<div class="explorer-empty-msg">Querying pharmacokinetic knowledge graph...</div>';
      });
      ['pos-count', 'neg-count', 'neut-count'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.textContent = '…';
      });
    },

    renderError(msg) {
      const safe = MolecularRenderer.escapeAttr(msg);
      ['explorer-col-positive', 'explorer-col-negative', 'explorer-col-neutral'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = `<div class="explorer-empty-msg">${safe}</div>`;
      });
      ['pos-count', 'neg-count', 'neut-count'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.textContent = '0 items';
      });
    },

    render() {
      const data = this.explorerData;
      if (!data || !data.interactions) return;

      const items = data.interactions || [];

      // Group into Negative (Unsafe/High), Neutral (Caution/Moderate), Positive (Safe/Compatible)
      const neg = items.filter((i) => i.risk === 'unsafe');
      const neut = items.filter((i) => i.risk === 'neutral');
      const pos = items.filter((i) => i.risk === 'safe');

      const posCol = document.getElementById('explorer-col-positive');
      const negCol = document.getElementById('explorer-col-negative');
      const neutCol = document.getElementById('explorer-col-neutral');
      const posCount = document.getElementById('pos-count');
      const negCount = document.getElementById('neg-count');
      const neutCount = document.getElementById('neut-count');

      if (posCount) posCount.textContent = `${pos.length} ${pos.length === 1 ? 'item' : 'items'}`;
      if (negCount) negCount.textContent = `${neg.length} ${neg.length === 1 ? 'item' : 'items'}`;
      if (neutCount) neutCount.textContent = `${neut.length} ${neut.length === 1 ? 'item' : 'items'}`;

      const activeEntity = data.name || this.selectedEntity;
      if (negCol) negCol.innerHTML = this.buildCardsHTML(neg, activeEntity);
      if (neutCol) neutCol.innerHTML = this.buildCardsHTML(neut, activeEntity);
      if (posCol) posCol.innerHTML = this.buildCardsHTML(pos, activeEntity);

      const headerSub = document.querySelector('.explorer-header-card .explorer-subtitle');
      if (headerSub) {
        const modeLabel = this.mode === 'drug'
          ? `Medication: ${data.name} (${data.drug_class || 'Therapeutic'}) • ${items.length} Interactions Recorded.`
          : `Food Substrate: ${data.name} (${data.food_category || 'Dietary'}) • ${items.length} Interacting Drugs Recorded.`;
        headerSub.textContent = `${modeLabel} Click any card for detailed SHAP explainability and alternatives.`;
      }
    },

    buildCardsHTML(items, activeEntity) {
      if (!items.length) {
        return '<div class="explorer-empty-msg">No interaction statements matching criteria in this category.</div>';
      }

      return items.map((item) => {
        const drug = this.mode === 'drug' ? activeEntity : (item.drug_name || activeEntity);
        const food = this.mode === 'drug' ? (item.food_name || 'Dietary Substrate') : activeEntity;
        const targetTitle = this.mode === 'drug' ? item.food_name : item.drug_name;
        const subLabel = this.mode === 'drug' ? (item.food_category || 'Dietary Substrate') : (item.drug_class || 'Medication');
        const badgeClass = item.risk === 'unsafe' ? 'is-unsafe' : (item.risk === 'neutral' ? 'is-caution' : 'is-safe');
        const badgeLabel = item.severity || (item.risk === 'unsafe' ? 'AVOID' : (item.risk === 'neutral' ? 'CAUTION' : 'SAFE'));
        const riskScore = item.risk_score || item.riskScore || PharmacologyEngine.computeRiskScore(item.risk, item.severity, item.confidence, drug, food);
        const evidenceSrc = item.evidence_source || (item.source === 'clinical_monograph' ? 'Strong Clinical Evidence' : 'ML Estimate');
        const recommendation = item.recommendation || item.clinical_guidance || 'Monitor therapy and timing.';

        return `
        <article class="food-interaction-card" data-drug="${MolecularRenderer.escapeAttr(drug)}" data-food="${MolecularRenderer.escapeAttr(food)}" style="cursor: pointer;" title="Click to view SHAP explainability & alternatives">
          <div class="food-card-header">
            <div>
              <h3 class="food-card-name">${MolecularRenderer.escapeAttr(targetTitle)}</h3>
              <span class="mono-hint" style="font-size: 0.68rem; color: var(--ink-muted);">${MolecularRenderer.escapeAttr(subLabel)}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 4px;">
              <span class="mono-badge" style="font-size: 0.63rem; padding: 2px 6px; font-weight: 700;">RISK: ${riskScore}/100</span>
              <span class="example-badge ${badgeClass}" style="font-size: 0.64rem; padding: 2px 7px;">${MolecularRenderer.escapeAttr(badgeLabel)}</span>
            </div>
          </div>

          <div class="food-bioactive-row">
            <span class="bioactive-label">BIOACTIVE COMPOUND</span>
            <span class="bioactive-value">${MolecularRenderer.escapeAttr(item.bioactive_compound || 'Active Molecule')}</span>
          </div>

          <p class="food-effect-desc">${MolecularRenderer.escapeAttr(item.mechanism || '')}</p>

          <div class="food-recommendation-row" style="font-size: 0.74rem; color: var(--ink-secondary); margin: 6px 0 8px; line-height: 1.35; padding: 4px 8px; background: rgba(36, 112, 122, 0.05); border-left: 2px solid var(--accent-primary); border-radius: 2px;">
            <strong style="color: var(--ink-primary);">Recommendation:</strong> ${MolecularRenderer.escapeAttr(recommendation)}
          </div>

          <div style="background-color: var(--bg-app); border: 1px solid var(--border-subtle); border-radius: 6px; padding: 6px 10px; font-size: 0.72rem; display: flex; align-items: center; justify-content: space-between;">
            <span class="mono-hint" style="color: var(--accent-primary); font-weight: 600;">${MolecularRenderer.escapeAttr(evidenceSrc)}</span>
            <span class="mono-hint">CONFIDENCE: ${MolecularRenderer.escapeAttr(item.confidence || '98%')}</span>
          </div>

          <div class="food-card-footer" style="display: flex; align-items: center; justify-content: space-between; gap: 8px;">
            <button type="button" class="inline-action-link" style="border: none; background: transparent; color: var(--accent-primary); font-size: 0.76rem; font-weight: 600; cursor: pointer; padding: 0;">
              Inspect Monograph &amp; SHAP &rarr;
            </button>
            <button type="button" class="btn-analyze-hub" data-drug="${MolecularRenderer.escapeAttr(drug)}" data-food="${MolecularRenderer.escapeAttr(food)}" title="Load into 3D Molecular Canvas">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="11" cy="11" r="8"></circle>
                <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
              </svg>
              <span>Analyze</span>
            </button>
          </div>
        </article>`;
      }).join('');
    },

    async openDetailModal(drugName, foodName) {
      const modal = document.getElementById('explorer-detail-modal');
      const modalTitle = document.getElementById('modal-interaction-title');
      const modalBody = document.getElementById('modal-body-content');
      if (!modal || !modalBody) return;

      modal.hidden = false;
      if (modalTitle) modalTitle.textContent = `${drugName} + ${foodName}`;
      modalBody.innerHTML = '<div class="explorer-empty-msg">Generating comprehensive SHAP explainability and clinical monograph...</div>';

      try {
        const res = await fetch(`/api/explorer/interaction/${encodeURIComponent(drugName)}/${encodeURIComponent(foodName)}`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        const badgeClass = data.risk === 'unsafe' ? 'is-unsafe' : (data.risk === 'neutral' ? 'is-caution' : 'is-safe');
        const shap = data.shap_explanation || {};

        const shapAvailable =
          shap.available === true &&
          shap.additivity_verified === true;

        const groups = shapAvailable &&
          Array.isArray(shap.groups) ? shap.groups : [];

        const topDescs = shapAvailable &&
          Array.isArray(shap.top_descriptors)
          ? shap.top_descriptors : [];

        modalBody.innerHTML = `
          <!-- Primary Interaction Banner -->
          <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding-bottom: 14px; border-bottom: 1px solid var(--border-subtle);">
            <div>
              <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                <span class="example-badge ${badgeClass}" style="font-size: 0.78rem; padding: 4px 10px;">${MolecularRenderer.escapeAttr(data.severity)}</span>
                <span class="mono-badge" style="font-size: 0.72rem;">REPORTED SCORE: ${MolecularRenderer.escapeAttr(data.confidence || 'Unavailable')}</span>
              </div>
              <p style="margin: 0; font-size: 0.84rem; color: var(--ink-secondary);">
                <strong>${MolecularRenderer.escapeAttr(data.drug_name)}</strong> (${MolecularRenderer.escapeAttr(data.drug_class)}) &bull; 
                <strong>${MolecularRenderer.escapeAttr(data.food_name)}</strong> (${MolecularRenderer.escapeAttr(data.food_category)})
              </p>
            </div>
            <button type="button" class="btn-primary" id="modal-cta-analyze-btn" style="padding: 8px 16px; font-size: 0.84rem;">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:15px;height:15px;"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
              <span>Analyze in 3D Canvas</span>
            </button>
          </div>

          <!-- Bioactive Compound & Mechanism -->
          <div class="modal-section-card">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:16px;height:16px;color:var(--accent-primary);"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
              Bioactive Compound &amp; Molecular Mechanism
            </h3>
            <div class="food-bioactive-row" style="margin-bottom: 10px;">
              <span class="bioactive-label">INTERACTING BIOACTIVE SUBSTRATE</span>
              <span class="bioactive-value">${MolecularRenderer.escapeAttr(data.bioactive_compound)}</span>
            </div>
            <p style="margin: 0; font-size: 0.86rem; line-height: 1.55; color: var(--ink-primary);">
              ${MolecularRenderer.escapeAttr(data.mechanism)}
            </p>
          </div>

          <!-- Chronotherapy Timing Recommendations -->
          <div class="modal-section-card" style="border-left: 4px solid var(--accent-primary);">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:16px;height:16px;color:var(--accent-primary);"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
              Chronotherapy &amp; Dosing Separation Window
            </h3>
            <p style="margin: 0; font-size: 0.86rem; line-height: 1.5; color: var(--ink-primary);">
              ${MolecularRenderer.escapeAttr(data.timing_recommendations)}
            </p>
          </div>

          
<!-- SHAP Explainability Engine -->
<div class="modal-section-card">

  <div style="display:flex;align-items:center;
              justify-content:space-between;
              margin-bottom:12px;">

    <h3 style="margin:0;">
      LightGBM TreeSHAP Explainability
    </h3>

    <span class="mono-hint"
          style="font-size:0.68rem;font-weight:600;">
      ${shapAvailable
        ? '18 RDKIT DESCRIPTORS'
        : 'UNAVAILABLE'}
    </span>
  </div>

  ${shapAvailable ? `

    <p style="font-size:0.82rem;line-height:1.5;
              color:var(--ink-secondary);">

      <strong>Model Interpretation:</strong>
      ${MolecularRenderer.escapeAttr(
          shap.plain_english || ''
      )}
    </p>

    <div style="display:flex;gap:12px;
                flex-wrap:wrap;margin-bottom:14px;">

      <span class="mono-badge">
        Model class: ${Number(shap.predicted_class)}
      </span>

      <span class="mono-badge">
        Additivity verified
      </span>

    </div>

    <div style="display:flex;
                flex-direction:column;gap:10px;">

      ${groups.map(g => {

        const pct = Math.min(
          100,
          Math.max(0, Number(g.impact_pct) || 0)
        );

        const value = Number(g.shap_value) || 0;

        const signedValue =
          (value > 0 ? '+' : '') + value.toFixed(4);

        return `
          <div class="shap-meter-row">

            <div class="shap-meter-labels">

              <span style="font-weight:600;">
                ${MolecularRenderer.escapeAttr(g.label)}
              </span>

              <span class="mono-hint">
                ${pct.toFixed(1)}%
              </span>

            </div>

            <div class="shap-meter-track">
              <div class="shap-meter-fill"
                   style="width:${pct}%;
                          min-width:0;">
              </div>
            </div>

            <span style="font-size:0.72rem;
                         color:var(--ink-muted);">

              Net SHAP: ${signedValue}

              (${value > 0
                ? 'Increases class score'
                : value < 0
                ? 'Decreases class score'
                : 'No net contribution'})

            </span>

          </div>
        `;

      }).join('')}

    </div>

    <div style="margin-top:14px;
                padding-top:10px;
                border-top:1px dashed var(--border-subtle);">

      <strong class="mono-hint">
        TOP CONTRIBUTING DESCRIPTORS
      </strong>

      ${topDescs.map(d => {

        const value = Number(d.shap_value) || 0;

        const signedValue =
          (value > 0 ? '+' : '') + value.toFixed(4);

        return `
          <div style="display:flex;
                      justify-content:space-between;
                      gap:8px;padding:8px 0;">

            <span>
              ${MolecularRenderer.escapeAttr(d.name)}
            </span>

            <span class="mono-badge">
              ${signedValue}
              |
              ${Number(d.impact_pct).toFixed(1)}%
            </span>

          </div>
        `;

      }).join('')}

    </div>

    <p style="font-size:0.75rem;
              line-height:1.5;
              color:var(--ink-secondary);
              margin-top:14px;">

      Contribution percentages represent relative
      absolute SHAP magnitudes, not probabilities
      of an interaction. Signed values explain
      changes in the raw model class score.

      These explanations do not establish clinical
      safety, treatment effectiveness or biological
      causation.

    </p>

  ` : `

    <p style="font-size:0.84rem;
              color:var(--ink-secondary);">

      ${MolecularRenderer.escapeAttr(
          shap.plain_english ||
          'A reliable model explanation is unavailable.'
      )}

    </p>

  `}

</div>


          <!-- Safe Alternatives Grid -->
          <div class="modal-section-card">
            <h3>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:16px;height:16px;color:var(--risk-safe);"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
              Recommended Clinical Alternatives
            </h3>

            <div style="margin-bottom: 12px;">
              <span class="bioactive-label" style="display: block; margin-bottom: 6px;">COMPATIBLE FOOD ALTERNATIVES</span>
              <div class="alt-pill-grid">
                ${(data.alternative_foods || []).map((alt) => {
                  const isSafeNotice = (alt.name || '').toLowerCase().includes('no safer alternative');
                  return `
                  <div class="alt-pill-card" style="${isSafeNotice ? 'grid-column: 1 / -1; border-color: rgba(16, 185, 129, 0.4); background: rgba(16, 185, 129, 0.05);' : ''}">
                    <strong style="${isSafeNotice ? 'color: var(--risk-safe);' : ''}">${MolecularRenderer.escapeAttr(alt.name)}</strong>
                    <span class="mono-hint" style="color: var(--accent-primary); font-size: 0.7rem; display: block; margin-bottom: 2px;">${MolecularRenderer.escapeAttr(alt.bioactive)}</span>
                    <p>${MolecularRenderer.escapeAttr(alt.reason)}</p>
                  </div>
                `;}).join('')}
              </div>
            </div>

            <div>
              <span class="bioactive-label" style="display: block; margin-bottom: 6px;">ALTERNATIVE MEDICATIONS (PRESCRIBER OPTIONS)</span>
              <div class="alt-pill-grid">
                ${(data.alternative_medications || []).map((alt) => `
                  <div class="alt-pill-card">
                    <strong>${MolecularRenderer.escapeAttr(alt.name)}</strong>
                    <span class="mono-hint" style="color: var(--risk-neutral); font-size: 0.7rem; display: block; margin-bottom: 2px;">${MolecularRenderer.escapeAttr(alt.bioactive)}</span>
                    <p>${MolecularRenderer.escapeAttr(alt.reason)}</p>
                  </div>
                `).join('')}
              </div>
            </div>
          </div>
        `;

        document.getElementById('modal-cta-analyze-btn')?.addEventListener('click', () => {
          this.closeDetailModal();
          DashboardUI.switchView('analyzer');
          DashboardUI.syncDrugInputs(data.drug_name);
          DashboardUI.syncFoodInputs(data.food_name);
          DashboardUI.handleAnalyze();
        });

      } catch (err) {
        modalBody.innerHTML = `<div class="explorer-empty-msg">Could not load monograph details: ${MolecularRenderer.escapeAttr(err.message)}</div>`;
      }
    },

    closeDetailModal() {
      const modal = document.getElementById('explorer-detail-modal');
      if (modal) modal.hidden = true;
    }
  };

  /* ------------------------------------------------------------------------
     10. Floating AI Pharmacist Assistant Controller
     ------------------------------------------------------------------------ */
  const AIPharmacistController = {
    isOpen: false,
    messages: [],

    init() {
      const fab = document.getElementById('ai-pharmacist-fab');
      const closeBtn = document.getElementById('ai-pharmacist-close-btn');
      const form = document.getElementById('ai-chat-form');
      const input = document.getElementById('ai-chat-input');
      const tray = document.getElementById('ai-prompts-tray');

      if (fab) {
        fab.addEventListener('click', () => this.toggle());
      }
      if (closeBtn) {
        closeBtn.addEventListener('click', () => this.close());
      }
      if (form) {
        form.addEventListener('submit', (e) => {
          e.preventDefault();
          const q = (input.value || '').trim();
          if (!q) return;
          input.value = '';
          this.handleQuery(q);
        });
      }
      if (tray) {
        tray.querySelectorAll('.ai-prompt-chip').forEach((chip) => {
          chip.addEventListener('click', () => {
            const prompt = chip.dataset.prompt;
            this.handleQuery(prompt);
          });
        });
      }

      // Delegate CTA analyze clicks in chat messages
      document.getElementById('ai-messages-stream')?.addEventListener('click', (e) => {
        const btn = e.target.closest('.ai-msg-cta-btn');
        if (!btn) return;
        const drug = btn.dataset.ctaDrug;
        const food = btn.dataset.ctaFood;
        this.close();
        DashboardUI.switchView('analyzer');
        DashboardUI.syncDrugInputs(drug);
        DashboardUI.syncFoodInputs(food);
        DashboardUI.handleAnalyze();
      });

      this.renderInitialGreeting();
    },

    open() {
      const win = document.getElementById('ai-pharmacist-window');
      const fab = document.getElementById('ai-pharmacist-fab');
      if (win) win.hidden = false;
      if (fab) fab.setAttribute('aria-expanded', 'true');
      this.isOpen = true;
      setTimeout(() => {
        document.getElementById('ai-chat-input')?.focus();
      }, 100);
    },

    close() {
      const win = document.getElementById('ai-pharmacist-window');
      const fab = document.getElementById('ai-pharmacist-fab');
      if (win) win.hidden = true;
      if (fab) fab.setAttribute('aria-expanded', 'false');
      this.isOpen = false;
    },

    toggle() {
      if (this.isOpen) {
        this.close();
      } else {
        this.open();
      }
    },

    renderInitialGreeting() {
      const p = AuthController.profile;
      const name = p ? p.name : 'there';
      this.messages = [
        {
          role: 'assistant',
          text: `Hello ${MolecularRenderer.escapeAttr(name)}! I am your AI Pharmacist. Ask me any clinical questions regarding your medications, potential food interactions, optimal dosing timing, or safe dietary alternatives.`,
          tag: 'CLINICAL PHARMACOLOGY COPILOT'
        }
      ];
      this.renderStream();
    },

    async handleQuery(query) {
      this.messages.push({ role: 'user', text: query });
      this.renderStream();

      // Show temporary typing indicator
      const streamEl = document.getElementById('ai-messages-stream');
      const typingId = `ai-typing-${Date.now()}`;
      if (streamEl) {
        const typingEl = document.createElement('div');
        typingEl.id = typingId;
        typingEl.className = 'ai-msg is-assistant';
        typingEl.innerHTML = `
          <span class="ai-msg-sender">AI PHARMACIST</span>
          <div class="ai-msg-bubble"><p style="opacity:0.68;font-style:italic;">Consulting clinical pharmacology intelligence...</p></div>
        `;
        streamEl.appendChild(typingEl);
        streamEl.scrollTop = streamEl.scrollHeight;
      }

      let answer = null;
      try {
        const uid = Number(localStorage.getItem('nutrichem_user_id')) || (AuthController.profile && AuthController.profile.id) || 1;
        const resp = await fetch('/api/chatbot/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            message: query,
            user_id: uid,
            patient_profile: AuthController.profile,
            recent_interaction: DashboardUI.history[0] || null,
            conversation_history: (this.messages || []).slice(-8)
          })
        });

        if (resp.ok) {
          const payload = await resp.json();
          answer = {
            role: 'assistant',
            text: payload.reply || payload.explanation,
            tag: payload.tag || 'CLINICAL PHARMACOLOGY COPILOT',
            ctaDrug: payload.ctaDrug || null,
            ctaFood: payload.ctaFood || null
          };
        }
      } catch (err) {
        console.warn('Backend chatbot unreachable, using clinical fallback:', err);
      }

      const tEl = document.getElementById(typingId);
      if (tEl) tEl.remove();

      if (!answer) {
        answer = {
          role: 'assistant',
          text: 'I apologize, but I could not reach the clinical intelligence service. Please check your connection and try again.',
          tag: 'CONNECTION ERROR'
        };
      }

      this.messages.push(answer);
      this.renderStream();
    },

    formatMessageContent(rawText) {
      if (!rawText) return '';
      const text = String(rawText).trim();

      const lines = text.split(/\r?\n/);
      const out = [];
      let inList = false;

      const sectionEmojis = ['✅', '💊', '⚕️', '🥗', '📌', '🔬', '💡', '⚠️', 'ℹ️'];

      const renderInline = (str) => {
        let s = MolecularRenderer.escapeAttr(str);
        // Bold: **text**
        s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        // Inline code: `code`
        s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
        return s;
      };

      for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();

        if (!line) {
          if (inList) {
            out.push('</ul>');
            inList = false;
          }
          continue;
        }

        // 1. Check for Section Header (starts with emoji, ###, or **Header**)
        const isHeader = sectionEmojis.some((e) => line.startsWith(e)) ||
          line.startsWith('### ') ||
          (line.startsWith('**') && line.endsWith('**') && line.length < 50);

        if (isHeader) {
          if (inList) {
            out.push('</ul>');
            inList = false;
          }
          const cleanHeader = line.replace(/^###\s*/, '').replace(/^\*\*/, '').replace(/\*\*$/, '');
          out.push(`<div class="ai-section-title">${renderInline(cleanHeader)}</div>`);
          continue;
        }

        // 2. Check for Chemical Formula block:
        if (/^chemical\s+formula:?$/i.test(line)) {
          if (inList) {
            out.push('</ul>');
            inList = false;
          }
          const nextLine = (lines[i + 1] || '').trim();
          if (nextLine && !sectionEmojis.some((e) => nextLine.startsWith(e)) && !nextLine.startsWith('•') && !nextLine.startsWith('-')) {
            out.push(`
              <div class="ai-formula-box">
                <span class="ai-formula-label">Chemical Formula</span>
                <span class="ai-formula-code">${MolecularRenderer.escapeAttr(nextLine)}</span>
              </div>
            `);
            i++; // skip formula line
            continue;
          } else {
            out.push(`<div class="ai-formula-box"><span class="ai-formula-label">Chemical Formula</span></div>`);
            continue;
          }
        }

        // 3. Check for Bullet Points
        if (line.startsWith('•') || line.startsWith('- ') || line.startsWith('* ')) {
          if (!inList) {
            out.push('<ul>');
            inList = true;
          }
          const itemText = line.replace(/^[•\-\*]\s*/, '');
          out.push(`<li>${renderInline(itemText)}</li>`);
          continue;
        }

        // 4. Normal paragraph text
        if (inList) {
          out.push('</ul>');
          inList = false;
        }
        out.push(`<p>${renderInline(line)}</p>`);
      }

      if (inList) {
        out.push('</ul>');
      }

      return out.join('');
    },

    renderStream() {
      const container = document.getElementById('ai-messages-stream');
      if (!container) return;

      container.innerHTML = this.messages
        .map((m) => {
          const isUser = m.role === 'user';
          const sender = isUser ? 'YOU' : 'AI PHARMACIST';
          const tagHTML = m.tag ? `<span class="ai-msg-mechanism-tag">${MolecularRenderer.escapeAttr(m.tag)}</span>` : '';
          const ctaHTML =
            m.ctaDrug && m.ctaFood
              ? `<div><button type="button" class="ai-msg-cta-btn" data-cta-drug="${MolecularRenderer.escapeAttr(
                m.ctaDrug
              )}" data-cta-food="${MolecularRenderer.escapeAttr(m.ctaFood)}">Analyze ${MolecularRenderer.escapeAttr(
                m.ctaDrug
              )} + ${MolecularRenderer.escapeAttr(m.ctaFood)} in Hub</button></div>`
              : '';

          return `
          <div class="ai-msg ${isUser ? 'is-user' : 'is-assistant'}">
            <span class="ai-msg-sender">${sender}</span>
            <div class="ai-msg-bubble">
              ${this.formatMessageContent(m.text)}
              ${tagHTML}
              ${ctaHTML}
            </div>
          </div>
        `;
        })
        .join('');

      container.scrollTop = container.scrollHeight;
    }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => DashboardUI.init());
  } else {
    DashboardUI.init();
  }
})();
