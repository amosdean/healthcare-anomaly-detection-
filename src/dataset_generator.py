import encounter_generator
import numpy as np
# Dates
start = np.datetime64("2026-01-01")
end = np.datetime64("2026-12-31")

def generate_dataset(num_encounters, rng: np.random.Generator): 
    return [encounter_generator.generate_encounter(rng, start, end) for _ in range(num_encounters)]