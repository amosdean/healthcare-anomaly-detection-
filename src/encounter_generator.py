import encounter
import uuid

def generate_encounter(rng, start, end):
    encounter_type = encounter.generate_weighted_rnd(rng, encounter.encounter_type_weights)
    department = encounter.generate_department(rng, encounter_type)
    provider = encounter.generate_provider(department)
    admission_date = encounter.generate_rnd_date_in_range(rng, start, end)
    encounter_id = uuid.uuid4()
    patient_id = uuid.uuid4()
    diagnosis_code = encounter.random_code(encounter_type.name, rng, encounter.DX_POOLS)[0]
    procedure_code = encounter.random_code(encounter_type.name, rng, encounter.PX_POOLS)[0]
    total_charge = round(rng.uniform(100.0, 10000.0), 2)

    encounter = encounter.Encounter(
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
    return encounter