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
    def __init__(self, provider_id: uuid.UUID, provider_specialty: ProviderSpecialty):
        self.provider_id = provider_id
        self.provider_specialty = provider_specialty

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
    # discharge_date: datetime
    diagnosis_code: str
    procedure_code: str | None
    total_charge: float
    provider: Provider
    # provider_id: uuid.UUID

def generate_weighted_rnd(rng: np.random.Generator, weights: dict):
    population = list(weights.keys())
    return rng.choice(population, p=list(weights.values()))

def generate_department(rng: np.random.Generator, encounter_type: EncounterType):
    return np.random.choice(department_options[encounter_type])

def generate_provider(department: Department):
    provider_specialty = specialty_mapping[department]
    return Provider(
        provider_id=uuid.uuid4(),
        provider_specialty=provider_specialty
    )

def generate_rnd_date_in_range(rng: np.random.Generator, start: np.datetime64, end: np.datetime64):
    n_days = (end - start).astype(int) + 1  # +1 makes end inclusive
    offset = rng.integers(0, n_days)
    return start + np.timedelta64(offset, 'D')


DX_POOLS = {
    "OUTPATIENT": {
        "Z00.00": 20,   # general adult exam, no abnormal findings
        "I10": 15,      # essential hypertension
        "E11.9": 12,    # type 2 diabetes w/o complications
        "M54.50": 10,   # low back pain, unspecified
        "J06.9": 10,    # acute URI, unspecified
        "K21.9": 8,     # GERD w/o esophagitis
        "F32.A": 5,     # depression, unspecified
    },
    "INPATIENT": {
        "A41.9": 15,    # sepsis, unspecified organism
        "I50.9": 15,    # heart failure, unspecified
        "J18.9": 15,    # pneumonia, unspecified organism
        "J44.1": 10,    # COPD w/ acute exacerbation
        "N39.0": 10,    # UTI, site not specified
        "O80": 10,      # full-term uncomplicated delivery
    },
    "OBSERVATION": {
        "R07.9": 40,    # chest pain, unspecified
        "R55": 20,      # syncope
        "R10.9": 20,    # abdominal pain, unspecified
        "J45.901": 20,  # asthma, unspecified, w/ acute exacerbation
    },
    "EMERGENCY": {
        "R07.9": 20,
        "R10.9": 20,
        "S61.401A": 10, # open wound of hand, initial encounter
        "J06.9": 15,
        "N39.0": 15,
        "M54.50": 10,
        "I10": 10,
    },
}

PX_POOLS = {
    "OUTPATIENT": {  # CPT
        "99213": 25,     # established pt visit, low complexity
        "99214": 20,     # established pt visit, moderate complexity
        "99203": 6,      # new pt visit, low complexity
        "99396": 6,      # preventive visit, established, 40-64
        "36415": 10,     # venipuncture
        "85025": 5,      # CBC w/ differential
        "83036": 4,      # hemoglobin A1c
        "93000": 4,      # ECG w/ interpretation
        "97110": 6,      # therapeutic exercise (PT)
        "77067": 4,      # screening mammogram
        "45378": 3,      # diagnostic colonoscopy
        "90471": 3,      # immunization administration
    },
    "EMERGENCY": {  # CPT
        "99283": 25,     # ED visit, moderate
        "99284": 30,     # ED visit, high
        "99285": 15,     # ED visit, highest
        "71046": 8,      # chest x-ray, 2 views
        "70450": 5,      # CT head w/o contrast
        "74177": 5,      # CT abd/pelvis w/ contrast
        "93005": 6,      # ECG tracing only
        "12001": 3,      # simple wound repair, <=2.5 cm
        "96374": 3,      # IV push, single drug
    },
    "OBSERVATION": {  # CPT
        "93005": 25,     # ECG tracing only
        "71046": 20,     # chest x-ray
        "93306": 15,     # transthoracic echo, complete
        "78452": 10,     # nuclear stress test (SPECT)
        "74177": 10,     # CT abd/pelvis w/ contrast
        "36415": 20,     # venipuncture
    },
    "INPATIENT": {  # ICD-10-PCS
        None: 40,        # no coded procedure
        "10E0XZZ": 10,   # vaginal delivery
        "10D00Z1": 6,    # cesarean (low cervical)
        "5A1935Z": 6,    # mechanical ventilation <24 hrs
        "5A1945Z": 4,    # mechanical ventilation 24-96 hrs
        "02HV33Z": 5,    # central line (SVC)
        "5A1D70Z": 4,    # hemodialysis, intermittent
        "0FT44ZZ": 5,    # lap cholecystectomy
        "0DTJ4ZZ": 4,    # lap appendectomy
        "0DH63UZ": 3,    # PEG tube placement
        "4A023N7": 3,    # left heart catheterization
    },
}

# def random_code(patient_class, rng, x_pool):
#     out = np.empty(len(patient_class), dtype=object)
#     for cls, pool in x_pool.items():
#         mask = patient_class == cls
#         codes = list(pool)
#         p = np.array(list(pool.values()), dtype=float)
#         out[mask] = rng.choice(codes, size=mask.sum(), p=p / p.sum())
#     return out

def random_code(patient_class, rng, x_pool):
    # out = np.empty(len(patient_class), dtype=object)
    codes = list(x_pool[patient_class].keys())
    p = np.array(list(x_pool[patient_class].values()), dtype=float)
    return rng.choice(codes, size=len(patient_class), p=p / p.sum())

rng = np.random.default_rng(42)

encounters = []
encounter_results = Counter(
    encounters.append(generate_weighted_rnd(rng, encounter_type_weights))
    for _ in range(10_000)
)
department_results = Counter(
    generate_department(rng, encounters[i])
    for i in range(10_000)
)

# Dates
start = np.datetime64("2026-01-01")
end = np.datetime64("2026-12-31")

# n_days = (end - start).astype(int) + 1  # +1 makes end inclusive
# offsets = rng.integers(0, n_days, size=10)
# dates = start + offsets.astype("timedelta64[D]")

# print(dates)
# for _ in range(10):
#     admission_date = generate_rnd_date_in_range(rng, start, end)
#     print(f"Admission: {admission_date}")

# primary_code = random_code(patient_class, rng, PX_POOLS)

# print(encounter_results)
# print(department_    for cls, pool in x_pool.items():
for _ in range(10):
    encounter_type = generate_weighted_rnd(rng, encounter_type_weights)
    department = generate_department(rng, encounter_type)
    provider = generate_provider(department)
    admission_date = generate_rnd_date_in_range(rng, start, end)
    encounter_id = uuid.uuid4()
    patient_id = uuid.uuid4()
    diagnosis_code = random_code(encounter_type.name, rng, DX_POOLS)[0]
    procedure_code = random_code(encounter_type.name, rng, PX_POOLS)[0]
    total_charge = round(rng.uniform(100.0, 10000.0), 2)

    encounter = Encounter(
        encounter_id=encounter_id,
        patient_id=patient_id,
        encounter_type=encounter_type,
        admission_date=admission_date,
        diagnosis_code=diagnosis_code,
        procedure_code=procedure_code,
        total_charge=total_charge,
        provider=provider
    )

    print(encounter)