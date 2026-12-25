# HR Management - Module Odoo 17

## 📋 Description

Module Odoo 17 avancé pour la gestion et l'optimisation des ressources humaines, développé dans le cadre d'un projet académique Big Data.

Ce module étend les fonctionnalités RH natives d'Odoo avec :
- ✅ Gestion avancée des compétences et certifications
- ✅ Planification des ressources et des projets
- ✅ Affectation intelligente des employés
- ✅ Optimisation de la charge de travail
- ✅ Dashboard RH professionnel
- 🔄 Recommandations basées sur l'IA (en développement)

---

## 🎯 Objectifs du Projet

Ce module fait partie d'un système complet de gestion RH intégrant :
1. **Odoo 17** : Source de données dynamique et application opérationnelle
2. **Pipeline Big Data** : Extraction, transformation et analyse des données RH
3. **Data Warehouse** : Stockage et analyse historique
4. **Dashboard Analytique** : Visualisation et insights

---

## 🏗️ Architecture du Module

### Modèles Développés

#### 1. **Gestion des Compétences**
- `hr.skill.category` : Catégories de compétences (Technique, Soft Skills, Langues, etc.)
- `hr.skill` : Compétences individuelles
- `hr.skill.level` : Niveaux de maîtrise (Débutant, Intermédiaire, Avancé, Expert)
- `hr.employee.skill` : Compétences assignées aux employés avec certifications
- `hr.training` : Formations pour le développement des compétences

#### 2. **Gestion des Projets**
- `project.project.custom` : Projets avec gestion des ressources
- `project.task.custom` : Tâches avec exigences de compétences
- `project.resource.need` : Besoins détaillés en ressources

#### 3. **Affectation des Ressources**
- `hr.resource.assignment` : Affectations employés-projets-tâches
- `hr.resource.availability` : Disponibilité et capacité des employés

#### 4. **Dashboard et Reporting**
- `hr.management.dashboard` : Indicateurs RH en temps réel
- KPIs : Employés actifs, compétences, charges de travail, etc.

---

## 📦 Installation

### Prérequis
- Odoo 17.0
- Python 3.10+
- PostgreSQL 12+
- Modules Odoo standards : `hr`, `hr_contract`, `hr_holidays`, `hr_attendance`

### Étapes d'Installation

1. **Copier le module dans addons**
   ```bash
   cp -r custom_addons/hr_management /path/to/odoo/addons/
   ```

2. **Mettre à jour la liste des modules**
   - Aller dans Apps
   - Cliquer sur "Update Apps List"

3. **Installer le module**
   - Rechercher "HR Management"
   - Cliquer sur "Install"

4. **Configuration initiale**
   - Les données de démonstration (catégories et compétences de base) seront automatiquement créées
   - Configurer les groupes de sécurité pour les utilisateurs

---

## 👥 Rôles et Permissions

### Groupe HR Employee (`group_hr_user`)
**Permissions :**
- ✅ Consultation : employés, compétences, projets, tâches
- ✅ Gestion : ses propres compétences, congés, présences
- ✅ Affectations : voir ses propres affectations

### Groupe HR Manager (`group_hr_manager`)
**Permissions :**
- ✅ Toutes les permissions HR Employee
- ✅ Gestion complète : employés, compétences, projets, affectations
- ✅ Accès dashboard
- ✅ Validation des affectations
- ✅ Création de besoins en ressources

### Groupe HR Administrator (`group_hr_admin`)
**Permissions :**
- ✅ Toutes les permissions HR Manager
- ✅ Configuration système
- ✅ Gestion des catégories et niveaux de compétences

---

## 🔧 Fonctionnalités Détaillées

### 1. Gestion des Compétences

#### Catégorisation
- Création de catégories personnalisées
- Organisation hiérarchique des compétences
- Codes couleur pour identification visuelle

#### Niveaux de Maîtrise
- Définition de niveaux par compétence
- Valeurs numériques pour comparaison (1-5)
- Descriptions détaillées par niveau

#### Certifications
- Enregistrement des certifications obtenues
- Suivi des dates d'expiration
- Numéros de certification et organismes émetteurs

#### Formations
- Planification de sessions de formation
- Association compétences-formations
- Suivi des participants et coûts

### 2. Gestion des Projets et Tâches

#### Projets
- États : Draft, Planning, In Progress, On Hold, Completed, Cancelled
- Priorités : Low, Normal, High, Urgent
- Suivi : dates, manager, département, progression

#### Tâches
- Hiérarchie : tâches et sous-tâches
- Compétences requises : liaison many2many avec hr.skill
- Estimation : heures de travail, nombre de ressources
- Progression : pourcentage d'avancement

#### Besoins en Ressources
- Spécification détaillée : compétences, niveau minimum, nombre de personnes
- Périodes : dates de début et fin
- Statuts : Open, Partially Filled, Filled

### 3. Affectation des Ressources

#### Workflow d'Affectation
1. **Draft** : Création de l'affectation
2. **Proposed** : Proposition (manuelle ou par IA)
3. **Assigned** : Approuvée par le manager
4. **In Progress** : En cours d'exécution
5. **Completed** : Terminée

#### Validation de Disponibilité
- Vérification automatique des surcharges (>100%)
- Alerte si l'employé est déjà affecté sur la période
- Calcul du pourcentage d'allocation total

#### Recommandations IA
- Score de correspondance (0-100)
- Raison de la recommandation
- Champ `is_recommended` pour identification

### 4. Dashboard RH

#### Indicateurs Actuels
- **Employés** : Total, Actifs, En congé, Inactifs
- **Organisation** : Nombre de départements
- **Congés** : En attente, Approuvés
- **Présences** : Nombre d'enregistrements, heures totales (30 derniers jours)

#### Indicateurs à Venir (Phase 7)
- Répartition par département (graphique)
- Répartition des compétences (graphique)
- Taux d'utilisation des ressources
- Taux de surcharge/sous-utilisation
- Couverture des besoins en compétences

---

## 🔍 Différences Odoo Standard vs Personnalisations

### ✅ Fonctionnalités Odoo 17 Standard Utilisées

| Module | Fonctionnalité | Usage |
|--------|----------------|-------|
| `hr` | Gestion employés | Extension avec `joining_date`, `employment_status` |
| `hr` | Départements | Utilisé tel quel |
| `hr_contract` | Contrats | Utilisé tel quel |
| `hr_holidays` | Congés | Utilisé pour calcul disponibilité |
| `hr_attendance` | Présences | Utilisé pour calcul heures travaillées |

### 🔧 Développements Personnalisés

| Modèle | Type | Raison |
|--------|------|--------|
| `hr.skill`, `hr.skill.category`, `hr.skill.level` | **Nouveau** | Odoo standard n'a pas de gestion structurée des compétences avec niveaux |
| `hr.employee.skill` | **Nouveau** | Liaison employés-compétences avec certifications |
| `hr.training` | **Nouveau** | Suivi des formations liées aux compétences |
| `project.project.custom` | **Nouveau** | Gestion de projet orientée ressources (Odoo Project est trop générique) |
| `project.task.custom` | **Nouveau** | Tâches avec exigences de compétences spécifiques |
| `project.resource.need` | **Nouveau** | Spécification détaillée des besoins (inexistant dans Odoo) |
| `hr.resource.assignment` | **Nouveau** | Affectation avec workflow d'approbation et IA |
| `hr.resource.availability` | **Nouveau** | Suivi disponibilité et capacité (inexistant) |
| `hr.management.dashboard` | **Nouveau** | Dashboard personnalisé avec KPIs métier |

### 📊 Champs Ajoutés sur Modèles Standards

#### `hr.employee` (héritage)
- `joining_date` : Date d'entrée (inexistant en standard)
- `employment_status` : Statut emploi Active/On Leave/Inactive (plus précis que `active`)
- `skill_ids` : One2many vers compétences
- `skill_count`, `certified_skill_count` : Compteurs

---

## 📱 Vues et Interface

### Menus Principaux
```
HR Management
├── Dashboard (Managers uniquement)
├── Employees
├── Skills
│   ├── All Skills
│   ├── Skill Categories
│   ├── Employee Skills
│   └── Trainings
├── Projects & Resources
│   ├── Projects
│   ├── Tasks
│   ├── Resource Needs
│   └── Assignments
├── Departments
├── Contracts
├── Time Off
└── Attendances
```

### Types de Vues Disponibles
- **Tree** : Vues liste avec décoration colorée
- **Form** : Formulaires détaillés avec onglets
- **Kanban** : Cartes visuelles par statut
- **Calendar** : Vue calendrier pour affectations
- **Gantt** : Timeline des affectations
- **Search** : Filtres et regroupements avancés

---

## 🔗 Intégration Big Data

### Champs Exposés pour XML-RPC

Tous les modèles sont accessibles via XML-RPC pour l'extraction :

```python
# Exemple extraction compétences employés
models.execute_kw(db, uid, password,
    'hr.employee.skill', 'search_read',
    [[]], 
    {'fields': ['employee_id', 'skill_id', 'level_value', 'is_certified']}
)
```

### Modèles Clés pour Analytics
1. **hr.employee** : Données employés + compétences
2. **hr.employee.skill** : Matrice compétences-employés
3. **hr.resource.assignment** : Historique affectations
4. **project.project.custom** : Projets et KPIs
5. **project.task.custom** : Tâches et exigences

### ⚠️ Compatibilité Scripts Existants
- ✅ Champs standards préservés
- ✅ Noms techniques inchangés
- ✅ Relations maintenues
- 🔄 Nouveaux modèles documentés pour extension scripts

---

## 🧪 Tests et Validation

### Scénarios de Test

#### Test 1 : Gestion des Compétences
1. Créer une catégorie "Programming"
2. Créer une compétence "Python" avec 4 niveaux
3. Assigner Python niveau Intermédiaire à un employé
4. Ajouter une certification
5. Vérifier affichage dans fiche employé

#### Test 2 : Création Projet
1. Créer un projet "ERP Migration"
2. Ajouter 3 tâches avec compétences requises
3. Définir un besoin en ressource : 2 développeurs Python
4. Vérifier calcul progression projet

#### Test 3 : Affectation Employé
1. Créer une affectation : Employé A → Projet X → Tâche Y
2. Définir allocation 50%, dates 01/02-28/02
3. Proposer l'affectation
4. Approuver en tant que manager
5. Vérifier statut "Assigned"
6. Créer affectation overlapping 60% → doit bloquer

#### Test 4 : Dashboard
1. Ouvrir dashboard en tant que manager
2. Vérifier statistiques dynamiques
3. Cliquer sur boutons → doit ouvrir vues filtrées

### Commandes de Test
```bash
# Mise à jour module après modifications
odoo-bin -u hr_management -d your_database

# Mode debug
odoo-bin -d your_database --dev=all

# Tests unitaires (si implémentés)
odoo-bin -d test_db --test-enable --stop-after-init -i hr_management
```

---

## 🚀 Prochaines Phases

### Phase 5 : Planification Avancée (À venir)
- Vue planning ressources style Gantt
- Calcul automatique disponibilités
- Détection conflits de planning

### Phase 6 : Algorithme de Matching IA (À venir)
- Scoring multi-critères (compétences, disponibilité, charge, département)
- Recommandations automatiques
- Explications des scores

### Phase 7 : Dashboard Avancé (À venir)
- Graphiques JS interactifs
- Filtres par période/département
- Export PDF des rapports
- KPIs avancés (utilisation, surcharge, couverture besoins)

### Phase 8 : Optimisation Charge de Travail (À venir)
- Détection surcharges/sous-utilisations
- Suggestions de rééquilibrage
- Simulation scénarios d'affectation

---

## 📝 Notes Importantes

### Choix Techniques

1. **Modèles Custom vs Extension Odoo Project**
   - **Choix** : Modèles custom `project.project.custom`
   - **Raison** : Besoin de champs spécifiques RH non présents dans Project standard
   - **Alternative** : Héritage possible mais complexifie la migration

2. **TransientModel pour Dashboard**
   - **Choix** : `models.TransientModel`
   - **Raison** : Pas de stockage nécessaire, calculs à la volée
   - **Avantage** : Toujours à jour, pas de cron à gérer

3. **Validation Over-Allocation**
   - **Choix** : Contrainte Python avec levée ValidationError
   - **Raison** : Empêche erreurs de planification
   - **Limitation** : Peut bloquer affectations complexes (seuil 100% strict)

### Limitations Actuelles

1. **Pas de vue Planning natif Odoo** : Gantt basique uniquement
2. **Pas d'algorithme IA** : Champs préparés mais logique à implémenter
3. **Dashboard sans graphiques JS** : Nécessite développement QWeb/JS custom
4. **Pas de gestion multi-projets** : Un employé = une affectation par période

---

## 🤝 Support et Contribution

### Contact
- **Projet** : Système de gestion RH basé sur Big Data
- **Module** : HR Management Odoo 17
- **Cadre** : Projet académique

### Ressources
- [Documentation Odoo 17](https://www.odoo.com/documentation/17.0/)
- [Odoo ORM API](https://www.odoo.com/documentation/17.0/developer/reference/backend/orm.html)
- [XML Views Guide](https://www.odoo.com/documentation/17.0/developer/reference/backend/views.html)

---

## 📄 Licence

LGPL-3 (Comme Odoo Community Edition)

---

## 📅 Historique des Versions

### Version 17.0.1.0.0 (Actuelle)
- ✅ Phase 1 : Audit complet
- ✅ Phase 2 : Stabilisation dashboard et vues
- ✅ Phase 3 : Gestion complète des compétences
- ✅ Phase 4 : Gestion projets, tâches et affectations
- 🔄 Phase 5-8 : En développement

---

**Développé avec ❤️ pour l'optimisation des ressources humaines**
