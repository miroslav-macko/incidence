#!/usr/bin/env python3
import h5py
import os


# Now make it into a function for multiple files
def merge_hdf5_files(file_list):
    # Check if file_list is a list of strings
    if not all(isinstance(item, str) for item in file_list):
        raise TypeError("file_list must be a list of strings")

    h5_file_merged = h5py.File("PKA_merged.hdf5", "w")
    # Create top level dataset holding most important summary data of all runs:
    # energy, azimuth, zenith, n_vacancies, potential_energy_loss, potential_energy_loss_per_vacancy
    # These can later be used for fast histogramming and plotting
    summary_values = h5_file_merged.create_dataset("summary_values", (len(file_list), 6), dtype="f")

    # Merge the files
    for i, file in enumerate(file_list):
        h5_file_source = h5py.File(file, "r")
        h5_file_merged.create_group("file_" + str(i))

        # Copy all the datasets and their attributes from the source file to the merged file
        for key in h5_file_source.keys():
            h5_file_source.copy(h5_file_source[key], h5_file_merged["file_" + str(i)])

        # Copy all attributes from the source file to the merged file
        for key in h5_file_source.attrs.keys():
            h5_file_merged["file_" + str(i)].attrs[key] = h5_file_source.attrs[key]

        # Copy the summary values to the top level dataset
        summary_values[i, 0] = h5_file_source.attrs["energy"]
        summary_values[i, 1] = h5_file_source.attrs["azimuth"]
        summary_values[i, 2] = h5_file_source.attrs["zenith"]
        summary_values[i, 3] = h5_file_source["run_2"]["Vacancies"][-1]
        summary_values[i, 5] = h5_file_source.attrs["Potential energy loss per vacancy"]
        summary_values[i, 4] = summary_values[i, 3] * summary_values[i, 5]

        h5_file_source.close()
    h5_file_merged.close()

#print("Current working directory:", os.getcwd())
print("Folders in current directory:", os.listdir("."))

# Gather all PKA*.hdf5 files in the current directory.
parent_dir = "."
h5_files = []

for folder in sorted(os.listdir(parent_dir)):
    folder_path = os.path.join(parent_dir, folder)
    if folder.isdigit() and os.path.isdir(folder_path):
        file_path = os.path.join(folder_path, "PKA.hdf5")
        if os.path.isfile(file_path):
            print("Found file: ", file_path)
            h5_files.append(file_path)

#for file in os.listdir("."):
    #if file.startswith("PKA") and file.endswith(".hdf5"):
 #       print("Found file: ", file)
  #      h5_files.append(file)

# Merge the HDF5 files.
print("Merging files to PKA_merged.hdf5 ...")
merge_hdf5_files(h5_files)