from dataclasses import dataclass
from enum import Enum
import datetime
import uuid 
import numpy as np
from collections import Counter

class EncounterType(Enum):
    OUTPATIENT = "OUTPATIENT"
    EMERGENCY = "EMERGENCY"
    INPATIENT = "INPATIENT"

class Department(Enum):
    CARDIOLOGY = "CARDIOLOGY"
    NEUROLOGY = "NEUROLOGY"
    ONCOLOGY = "ONCOLOGY"
    PEDIATRICS = "PEDIATRICS"
    ORTHOPEDICS = "ORTHOPEDICS"
    URGENT_CARE = "URGENT CARE"
    ICU = "ICU"
    NICU = "NICU"
    OR1 = "OR1"
    EMERGENCY_ROOM = "EMERGENCY ROOM"

class ProviderSpecialty(Enum):
    CARDIOLOGIST = "CARDIOLOGIST"
    NEUROLOGIST = "NEUROLOGIST"
    ONCOLOGIST = "ONCOLOGIST"
    PEDIATRICIAN = "PEDIATRICIAN"
    ORTHOPEDIC_SURGEON = "ORTHOPEDIC SURGEON"
    URGENT_CARE_PHYSICIAN = "URGENT CARE PHYSICIAN"
    EMERGENCY_PHYSICIAN = "EMERGENCY PHYSICIAN"
    INTENSIVIST = "INTENSIVIST"
    NEONATOLOGIST = "NEONATOLOGIST"
    SURGEON = "SURGEON"

class Provider:
    provider_id: uuid.UUID
    provider_specialty: ProviderSpecialty

department_options = {
    EncounterType.OUTPATIENT: [
        Department.CARDIOLOGY,
        Department.NEUROLOGY,
        Department.ONCOLOGY,
        Department.PEDIATRICS,
        Department.ORTHOPEDICS,
        Department.URGENT_CARE
    ],
    EncounterType.EMERGENCY: [
        Department.EMERGENCY_ROOM
    ],
    EncounterType.INPATIENT: [
        Department.ICU,
        Department.NICU,
        Department.OR1
    ]
}
    
encounter_type_weights = {
    EncounterType.OUTPATIENT: 0.70,
    EncounterType.EMERGENCY: 0.20,
    EncounterType.INPATIENT: 0.10
}

specialty_mapping = {
        Department.CARDIOLOGY: ProviderSpecialty.CARDIOLOGIST,
        Department.NEUROLOGY: ProviderSpecialty.NEUROLOGIST,
        Department.ONCOLOGY: ProviderSpecialty.ONCOLOGIST,
        Department.PEDIATRICS: ProviderSpecialty.PEDIATRICIAN,
        Department.ORTHOPEDICS: ProviderSpecialty.ORTHOPEDIC_SURGEON,
        Department.URGENT_CARE: ProviderSpecialty.URGENT_CARE_PHYSICIAN,
        Department.EMERGENCY_ROOM: ProviderSpecialty.EMERGENCY_PHYSICIAN,
        Department.ICU: ProviderSpecialty.INTENSIVIST,
        Department.NICU: ProviderSpecialty.NEONATOLOGIST,
        Department.OR1: ProviderSpecialty.SURGEON
    }
@dataclass
class Encounter:
    """
    Represents a single encounter in the dataset.
    """
    encounter_id: uuid.UUID
    patient_id: uuid.UUID
    encounter_type: EncounterType
    admission_date: datetime
    discharge_date: datetime
    diagnosis_code: str
    procedure_code: str | None
    total_charge: float
    provider: Provider
    # provider_id: uuid.UUID

def generate_weighted_rnd(rng: np.random.Generator, weights: dict):
    population = list(weights.keys())
    return rng.choice(population, p=list(weights.values()))

def generate_department(encounter_type: EncounterType):
    return np.random.choice(department_options[encounter_type])

def generate_provider(department: Department):
    provider_specialty = specialty_mapping[department]
    return Provider(
        provider_id=uuid.uuid4(),
        provider_specialty=provider_specialty
    )

rng = np.random.default_rng(42)

encounters = []
encounter_results = Counter(
    encounters.append(generate_weighted_rnd(rng, encounter_type_weights))
    for _ in range(10_000)
)
department_results = Counter(
    generate_department(encounters[i])
    for i in range(10_000)
)

print(encounter_results)
print(department_results)