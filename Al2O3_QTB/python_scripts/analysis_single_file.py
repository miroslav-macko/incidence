import numpy as np
import matplotlib.pyplot as plt
import h5py

# Open h5 file
f = h5py.File('../DATA/5/PKA.hdf5', 'r') #//../DATA/0/PKA.hdf5
print(f.keys())
print(f.attrs.keys())

f["run_2"].keys()
f["run_1"].keys()

def get_quantities(f, runs, quantities):
    q_x, q_y = [], []
    for run in runs:
        q_x.append(np.array(f[run][quantities[0]]))
        q_y.append(np.array(f[run][quantities[1]]))
    
    q_x = np.concatenate(q_x)
    q_y = np.concatenate(q_y)
    
    return q_x, q_y

runs = ["run_1", "run_2", "run_3", "run_4"]
quantities = ["Time", "TotEng"]

plt.plot(*get_quantities(f, runs, quantities))
plt.xlabel("Time / ps")
plt.ylabel("Total energy / eV")
# Draw vertical lines for each new run (get time at end of run)
plt.axvline(x=f[runs[0]]["Time"][0], color='gray', linewidth=.4)
for i in range(len(runs)):
    plt.axvline(x=f[runs[i]]["Time"][-1], color='gray', linewidth=.4)
plt.show()

runs = ["run_1", "run_2", "run_3", "run_4"]
quantities = ["Time", "PotEng"]

plt.plot(*get_quantities(f, runs, quantities))
plt.xlabel("Time / ps")
plt.ylabel("Potential energy / eV")
# Draw vertical lines for each new run (get time at end of run)
plt.axvline(x=f[runs[0]]["Time"][0], color='gray', linewidth=.4)
for i in range(len(runs)):
    plt.axvline(x=f[runs[i]]["Time"][-1], color='gray', linewidth=.4)
plt.show()

runs = ["run_1", "run_2", "run_3", "run_4"]
quantities = ["Time", "Temp"]

plt.plot(*get_quantities(f, runs, quantities))
plt.xlabel("Time / ps")
plt.ylabel("Temperature / K")
plt.yscale("log")
# Draw vertical lines for each new run (get time at end of run)
plt.axvline(x=f[runs[0]]["Time"][0], color='gray', linewidth=.4)
for i in range(len(runs)):
    plt.axvline(x=f[runs[i]]["Time"][-1], color='gray', linewidth=.4)
plt.show()

runs = ["run_2"]
quantities = ["Time", "Vacancies"]

plt.plot(*get_quantities(f, runs, quantities))
plt.xlabel("Time / ps")
plt.ylabel("Vacancies")
# Draw vertical lines for each new run (get time at end of run)
plt.axvline(x=f[runs[0]]["Time"][0], color='gray', linewidth=.4)
for i in range(len(runs)):
    plt.axvline(x=f[runs[i]]["Time"][-1], color='gray', linewidth=.4)
plt.show()



# Calculate average potential energy before PKA (run_1)
mean_PotEng_before = np.mean(f["run_1"]["PotEng"])
print("Average potential energy before PKA: ", mean_PotEng_before)
# Calculate average potential energy after PKA (run_4)
mean_PotEng_after = np.mean(f["run_4"]["PotEng"])
print("Average potential energy after PKA: ", mean_PotEng_after)
# Difference
print("Difference: ", mean_PotEng_after - mean_PotEng_before)

f.close()