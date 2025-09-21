#!/usr/bin/env python3
import h5py
import numpy as np
from ovito.io import import_file
from ovito.modifiers import WignerSeitzAnalysisModifier
import lammps_logfile

# Import the simulation data.
pipeline = import_file("dump.PKA.*", sort_particles=True)  # <-- Adjust this path!

# Perform Wigner-Seitz analysis.
ws_modifier = WignerSeitzAnalysisModifier(
    per_type_occupancies=True,
    affine_mapping=WignerSeitzAnalysisModifier.AffineMapping.ToReference)
pipeline.modifiers.append(ws_modifier)

# Initialize variables to store vacancy and antisite counts.
antisite_counts = []
vacancy_counts = []

# Define a modifier function to calculate vacancies and antisites.
def calculate_vacancies_and_antisites(frame, data):
    # total_vacancies  # Declare total_vacancies

    # Retrieve the two-dimensional array with the site occupancy numbers.
    occupancies = data.particles['Occupancy']

    # Get the site types as additional input:
    site_type = data.particles['Particle Type']

    # Calculate total occupancy of every site:
    total_occupancy = np.sum(occupancies, axis=1)

    # Calculate the number of vacancies for this frame = when total_occupancy is 0
    number_of_vacancies = np.sum(total_occupancy == 0)

    # Set up a particle selection by creating the Selection property:
    selection = data.particles_.create_property('Selection')

    # Select A-sites occupied by exactly one B-atom (the second entry of the Occupancy
    # array must be 1, and all others 0). Note that the Occupancy array uses 0-based
    # indexing, while atom type IDs are typically 1-based.
    selection[...] = (site_type == 1) & (occupancies[:, 1] == 1) & (total_occupancy == 1)

    # Calculate the number of antisites for this frame.
    antisite_count = np.count_nonzero(selection)
    antisite_counts.append(antisite_count)  # Store antisite count for this frame
    vacancy_counts.append(number_of_vacancies)  # Store vacancy count for this frame

    # Output the number of vacancies and antisite counts for this frame.
    data.attributes['Number_of_Vacancies'] = number_of_vacancies
    data.attributes['Antisite_Count'] = antisite_count

def test_function(func, frame):
    try:
        result = func(frame)
        return result
    except Exception as e:
        print("Function failed with error: {e}")
        return None  # or some other indication of failure


# Insert the modifier into the data pipeline.
pipeline.modifiers.append(calculate_vacancies_and_antisites)

# Calculate the number of vacancies and antisites for each frame.
for frame in range(pipeline.source.num_frames):
    #print(frame, ": ") 
    test_function(pipeline.compute, frame=frame)
    ##pipeline.compute(frame=frame)


# Open the LAMMPS log file
log = lammps_logfile.File("log.lammps")

# Calculate difference in potential energy between pre-run and post-run
potential_energy_start = log.partial_logs[1]["PotEng"].mean()
potential_energy_end = log.partial_logs[4]["PotEng"].mean()
print("Potential energy at start of PKA simulation: ", potential_energy_start, "eV")
print("Potential energy at end of PKA simulation: ", potential_energy_end, "eV")
print("Potential energy difference: ", np.round(potential_energy_end - potential_energy_start, 3), "eV")
if vacancy_counts[-1] == 0:
    print("No vacancies were created during the PKA simulation.")
else:
    print("Potential energy difference per vacancy: ",
          np.round((potential_energy_end - potential_energy_start) / vacancy_counts[-1], 3), "eV")


# We want to save all the data in the log file in a HDF5 file

# Create a new HDF5 file
h5_file = h5py.File("PKA.hdf5", "r+")
h5_file.attrs["Potential energy loss per vacancy"] = 0
if vacancy_counts[-1] != 0:
    h5_file.attrs["Potential energy loss per vacancy"] = (potential_energy_end - potential_energy_start)
    h5_file.attrs["Potential energy loss per vacancy"] /= vacancy_counts[-1]

# Save each run in a group
n_runs = len(log.partial_logs)
for i in range(n_runs):
    group = h5_file.create_group("run_" + str(i))
    # Save each column in a dataset
    for key in log.partial_logs[i].keys():
        group.create_dataset(key, data=log.partial_logs[i][key], compression="gzip")
h5_file["run_0"].attrs["Run name"] = "Pre-run minimisation"
h5_file["run_1"].attrs["Run name"] = "Pre-run"
h5_file["run_2"].attrs["Run name"] = "Main run"
h5_file["run_3"].attrs["Run name"] = "Post-run minimisation"
h5_file["run_4"].attrs["Run name"] = "Post-run"
h5_file["run_2"].create_dataset("Vacancies", data=vacancy_counts[::10], compression="gzip")
h5_file.close()