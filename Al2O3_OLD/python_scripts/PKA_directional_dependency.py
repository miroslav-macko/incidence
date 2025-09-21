import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
import h5py
import os
import pandas as pd

#Searched for input files '*merged*.hdf5' in the given directory
# https://stackoverflow.com/questions/10377998/how-can-i-iterate-over-files-in-a-given-directory
# https://stackoverflow.com/questions/29910988/get-absolute-path-of-file-in-python

parent_dir = "."
mergedFiles = []

for folder in sorted(os.listdir(parent_dir)):
    folder_path = os.path.join(parent_dir, folder)
    if os.path.isdir(folder_path):
        file_path = os.path.join(folder_path, "PKA_merged.hdf5")
        if os.path.isfile(file_path):
            print("Found file: ", file_path)
            mergedFiles.append(file_path)

#Open files and copy the required data in an array
data = []
for file in mergedFiles:
    print(file)
    h5_file = h5py.File(file, "r")
    for key, val in h5_file.items():
        print(key)
        if "file_" in key:
            data.append([val.attrs["pkaAtom"], val.attrs["energy"], val.attrs["azimuth"], val.attrs["zenith"], val.attrs["Potential energy loss per vacancy"]*val["run_2"]["Vacancies"][-1]])
    h5_file.close()

    #Convert data to pandas data frame
df = pd.DataFrame(data, columns=['pkaAtom', 'energy', 'azimuth', 'zenith', 'defEnergy'])

#Convert radiant to degree
def rad2deg(x):
    return x * 180.0 / np.pi

df['azimuth'] = rad2deg(df['azimuth'])
df['zenith'] = rad2deg(df['zenith'])
print(df)

#Add 6°x6° bins along (azimuth, zenith) to the data frame
df['azimuth_bin'] = pd.cut(df['azimuth'], np.linspace(0, 360, 61), right=True)
df['zenith_bin'] = pd.cut(df['zenith'], np.linspace(0, 180, 31), right=True)
print(df)

#Group frames by PKA and (azimuth, zenith)-bins
df_binned=df.groupby(['pkaAtom', 'azimuth_bin', 'zenith_bin'], observed=False)
#for name, group in df_binned:
#    print(name)
#    print(group)

# Mean energy and replace NaN with 0
df_agg = df_binned['defEnergy'].mean().fillna(0)
print(df_agg)

#Convert indexes back to columns
df_agg=df_agg.reset_index()
print(df_agg)

#Select Al-PKAs
df_agg_Al=df_agg[df_agg['pkaAtom']=='Al']
print(df_agg_Al)
#Select O-PKAs
df_agg_O=df_agg[df_agg['pkaAtom']=='O']
print(df_agg_O)

#Create the 2dim arrays with upper edges for the (azimuth, zenith)-bins and defEnery-binContent needed for the plot
def get_single_array(df_agg):
    ar_defEnergy=df_agg.pivot(index='zenith_bin', columns='azimuth_bin', values='defEnergy').to_numpy()
    ar_azimuth=df_agg.pivot(index='zenith_bin', columns='azimuth_bin', values='azimuth_bin').map(lambda x: x.right).to_numpy()
    ar_zenith=df_agg.pivot(index='zenith_bin', columns='azimuth_bin', values='zenith_bin').map(lambda x: x.right).to_numpy()
    return ar_defEnergy, ar_azimuth, ar_zenith

sing_ar_Al=get_single_array(df_agg_Al)
print(sing_ar_Al[0])
print(sing_ar_Al[1])
print(sing_ar_Al[2])
sing_ar_O=get_single_array(df_agg_O)
print(sing_ar_O[0])
print(sing_ar_O[1])
print(sing_ar_O[2])

def fix_array(sing_ar):
    # Plot expect azimuth/p, zenith/t arrays with the coordinates of all _4_ edges around a bin
    # i.e. [[[p_i, t_i], [p_i+1, t_i]],[[p_i, t_i+1], [p_i+1, t_i+1]]]
    # -> list_of_p=[[p_i, p_i+1],[p_i, p_i+1]] -> the columns have all the same value
    # -> list_of_t=[[t_i, t_i],[t_i+1, t_i+1]] -> the rows have all the same value
    # So far, we have only a list of the _upper_ edges, need to manually add the 
    # lower edges of the first bins along p- and t-axis.
    # Assume that lower edges are zero: p_0 = t_0 = 0
    ar_defEnergy = sing_ar[0]
    ar_azimuth = sing_ar[1]
    ar_zenith = sing_ar[2]
    
    # For azimuth ...
    #print(ar_azimuth)
    #print(ar_azimuth.shape)
    # ... copy the first row to match the new row of t_0 we'll add to the _zenith_ (see below)
    ar_azimuth = np.r_[[ar_azimuth[0]], ar_azimuth]
    # ... add a column of zeros as new, first column; these are the p_0
    ar_azimuth = np.c_[np.zeros(ar_azimuth.shape[0]), ar_azimuth]
    #print(ar_azimuth)
    #print(ar_azimuth.shape)
    
    # For zenith ...
    #print(ar_zenith)
    #print(ar_zenith.shape)
    # ... copy the first column to match the new column of p_0 we add to the _azimuth_ (see above)
    ar_zenith = np.c_[ar_zenith[: , 0], ar_zenith]
    # ... add a row of zreos as new, first row; these are the t_0
    ar_zenith = np.r_[[np.zeros(ar_zenith.shape[1])], ar_zenith]
    #print(ar_zenith)
    #print(ar_zenith.shape)
    return ar_defEnergy, ar_azimuth, ar_zenith

sing_ar_Al=fix_array(sing_ar_Al)
print(sing_ar_Al[0])
print(sing_ar_Al[1])
print(sing_ar_Al[2])
sing_ar_O=fix_array(sing_ar_O)
print(sing_ar_O[0])
print(sing_ar_O[1])
print(sing_ar_O[2])

#Try first a simple 2dim plot
# https://matplotlib.org/3.1.1/gallery/images_contours_and_fields/pcolor_demo.html#sphx-glr-gallery-images-contours-and-fields-pcolor-demo-py
def plot_2dim(data):
    ar_defEnergy = data[0]
    ar_azimuth = data[1]
    ar_zenith = data[2]
    
    fig = plt.figure()
    ax = fig.add_subplot()
    
    # Fix it with https://stackoverflow.com/questions/24791614/numpy-pcolormesh-typeerror-dimensions-of-c-are-incompatible-with-x-and-or-y
    p = ax.pcolor(
        ar_azimuth,
        ar_zenith,
        ar_defEnergy,
        cmap='viridis',
        vmin=ar_defEnergy.min(),
        vmax=ar_defEnergy.max(),
        shading='flat'
    )
    ax.set_xlabel('Azimuth / °')
    ax.set_ylabel('Zenith / °')
    ax.set_aspect('equal')
    # simple colorbar
    cbar = plt.colorbar(p, ax=ax, label='Mean defect Energy / eV', location='right', shrink=0.5)
    plt.grid()
    plt.show()
    
plot_2dim(sing_ar_Al)
plot_2dim(sing_ar_O)

mpl.rc('font', family='serif')
mpl.rc('font', serif='Century Schoolbook')
mpl.rc('text', usetex='false')

data_np = np.array(data)

data_Al_relevant = data_np[np.where(data_np[:, 0] == "Al")[0]][:, 2:5]
# Convert to float
data_Al_relevant = np.array(data_Al_relevant, dtype=float)

data_O_relevant = data_np[np.where(data_np[:, 0] == "O")[0]][:, 2:5]
# Convert to float
data_O_relevant = np.array(data_O_relevant, dtype=float)

zenith_bin_edges = np.linspace(0., np.pi, 31)

h_Al_zenith, _ = np.histogram(data_Al_relevant[:, 1], bins=zenith_bin_edges, weights=data_Al_relevant[:, 2])
h_Al_zenith /= np.histogram(data_Al_relevant[:, 1], bins=zenith_bin_edges)[0]
h_Al_zenith = np.concatenate([h_Al_zenith, [h_Al_zenith[-1]]])

h_O_zenith, _ = np.histogram(data_O_relevant[:, 1], bins=zenith_bin_edges, weights=data_O_relevant[:, 2])
h_O_zenith /= np.histogram(data_O_relevant[:, 1], bins=zenith_bin_edges)[0]
h_O_zenith = np.concatenate([h_O_zenith, [h_O_zenith[-1]]])

fig, ax3 = plt.subplots(1, 1, figsize=(8, 3))
ax3.fill_between(rad2deg(zenith_bin_edges), h_Al_zenith, step="post", color="#eb60e9", alpha=.2)
ax3.fill_between(rad2deg(zenith_bin_edges), h_O_zenith, step="post", color="#27004a", alpha=.2)

ax3.step(rad2deg(zenith_bin_edges), h_Al_zenith, label="Al", color="#eb60e9", where="post")
ax3.step(rad2deg(zenith_bin_edges), h_O_zenith, label="O", color="#27004a", where="post")
ax3.set_ylim(0, 15)
ax3.set_xlim(0, 180)
ax3.legend()
ax3.set_xlabel("Zenith angle / °")
ax3.set_ylabel("Mean defect energy / eV")
plt.show()

azmiuth_bin_edges = np.linspace(0., 2 * np.pi, 61)

h_Al, _ = np.histogram(data_Al_relevant[:, 0], bins=azmiuth_bin_edges, weights=data_Al_relevant[:, 2])
h_Al /= np.histogram(data_Al_relevant[:, 0], bins=azmiuth_bin_edges)[0]
h_Al = np.concatenate([h_Al, [h_Al[-1]]])

h_O, _ = np.histogram(data_O_relevant[:, 0], bins=azmiuth_bin_edges, weights=data_O_relevant[:, 2])
h_O /= np.histogram(data_O_relevant[:, 0], bins=azmiuth_bin_edges)[0]
h_O = np.concatenate([h_O, [h_O[-1]]])

fig, ax4 = plt.subplots(1, 1, figsize=(8, 3))
ax4.fill_between(rad2deg(azmiuth_bin_edges), h_Al, step="post", color="#eb60e9", alpha=.2)
ax4.fill_between(rad2deg(azmiuth_bin_edges), h_O, step="post", color="#27004a", alpha=.2)

ax4.step(rad2deg(azmiuth_bin_edges), h_Al, label="Al", color="#eb60e9", where="post")
ax4.step(rad2deg(azmiuth_bin_edges), h_O, label="O", color="#27004a", where="post")
ax4.set_ylim(0, 15)
ax4.set_xlim(0, 360)
ax4.legend()
ax4.set_xlabel("Azimuth angle / °")
ax4.set_ylabel("Mean defect energy / eV")
plt.show()

from typing import Union, List


#Try Mollweide projection
# https://stackoverflow.com/questions/66051124/how-to-plot-a-heatmap-of-coordinates-on-a-mollweide-projection

cm = 1/2.54  #Centimeters in inches
ar=16/9 #Aspect ratio 16:9
width=15*cm
height=width*ar


def plot_mollweide(data_: Union[np.ndarray, List[np.ndarray]],
                   filePrefix: str = '',
                   color: str = 'viridis',
                   ax: plt.Axes = None):
    ar_defEnergy, ar_azimuth, ar_zenith = data_
    
    # Coordinates need to be shifted and converted from degrees to radiants
    arc_azimuth = (ar_azimuth - 180.0) * np.pi / 180.0
    arc_zenith = (ar_zenith - 90.0) * np.pi / 180.0
    
    # Make the plot    
    if ax is None:
        fig_ = plt.figure(figsize=(width, height), dpi=300)
        ax = fig_.add_subplot(111, projection='mollweide')

    p = ax.pcolor(
        arc_azimuth,
        arc_zenith,
        ar_defEnergy,
        cmap=color,
        shading='flat',
        vmin=0,  #NaN entries were replaced with 0
        vmax=ar_defEnergy.max()
    )
    
    # Add the colorbar
    ax.grid(color="white", linewidth=0.25)
    # Change tick labels to white
    ax.tick_params(axis='x', colors="white")
    cbar = plt.colorbar(p, ax=ax, label='Mean defect energy / eV', location='top', pad=0.05, shrink=.6)
    #plt.savefig(filePrefix+'.png', bbox_inches='tight', dpi=300)
    #plt.savefig(filePrefix+'.eps', bbox_inches='tight')

# Create fig and ax objects
fig = plt.figure(constrained_layout=True, dpi=300, figsize=(width * 2, height / 2))
gs = fig.add_gridspec(ncols=3, nrows=2, width_ratios=[1, 1, .3], height_ratios=[1, .5], wspace=0.1, hspace=0.1)
ax1 = fig.add_subplot(gs[0, 0], projection='mollweide')
ax2 = fig.add_subplot(gs[0, 1], projection='mollweide')

#ax3 = fig.add_subplot(gs[0, 2])

ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0:2])

ax4.fill_between(rad2deg(azmiuth_bin_edges), h_Al, step="post", color="#eb60e9", alpha=.2)
ax4.fill_between(rad2deg(azmiuth_bin_edges), h_O, step="post", color="#27004a", alpha=.2)

ax4.step(rad2deg(azmiuth_bin_edges), h_Al, label="Al", color="#eb60e9", where="post")
ax4.step(rad2deg(azmiuth_bin_edges), h_O, label="O", color="#27004a", where="post")
ax4.set_ylim(0, 15)
ax4.set_xlim(0, 360)
ax4.legend()
ax4.set_xlabel("Azimuth angle / °")
ax4.set_ylabel("Mean defect energy / eV")
# Halve the width of the subplot
pos = ax4.get_position()
pos.x0 = pos.x0 + 0.05
pos.x1 = pos.x1 - 0.05
ax4.set_position(pos)

# Plot ax3, which is a marginalisation of the first two columns' y-values -> rotate by 90°
ax3.fill_betweenx(rad2deg(zenith_bin_edges) - 90, h_Al_zenith, step="post", color="#eb60e9", alpha=.2)
ax3.fill_betweenx(rad2deg(zenith_bin_edges) - 90, h_O_zenith, step="post", color="#27004a", alpha=.2)

ax3.step(np.roll(h_Al_zenith, 1), rad2deg(zenith_bin_edges) - 90, label="Al", color="#eb60e9", where="post")
ax3.step(np.roll(h_O_zenith, 1), rad2deg(zenith_bin_edges) - 90, label="O", color="#27004a", where="post")
ax3.set_xlim(0, 15)
ax3.set_ylim(-90, 90)
# legend below the plot
ax3.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=1)
ax3.set_xlabel("Mean defect\nenergy / eV")
ax3.set_ylabel("Zenith angle / °")
# Plot the x labels on top, not on bottom (and ticks)
ax3.xaxis.tick_top()
ax3.xaxis.set_label_position('top')
# Rotate y axis label by 180°
ax3.yaxis.get_label().set_rotation(-90)
# Add padding
ax3.yaxis.labelpad = 15
# Halve the height of the subplot
pos = ax3.get_position()
pos.y1 = pos.y0 + 1 * (pos.y1 - pos.y0)
pos.x0 = pos.x0 + 0.12
pos.x1 = pos.x1 + 0.12
ax3.set_position(pos)

plot_mollweide(sing_ar_Al, 'Al-PKA_meanDefectEnergy-vs-direction_Molleweide', 'spring', ax=ax1)
plot_mollweide(sing_ar_O, 'O-PKA_meanDefectEnergy-vs-direction_Molleweide', 'gist_heat', ax=ax2)

fig.savefig('./meanDefectEnergy-vs-direction_Molleweide.png', bbox_inches='tight', dpi=300)
plt.show()

# Calculate variance of mean defect energy for each bin: Var[X_bar] = sigma^2 / n
counts_Al_azimuth = np.histogram(data_Al_relevant[:, 0], bins=azmiuth_bin_edges)[0]

# New dict with lower bin edge as key and all values falling in the bin as data from data_Al_relevant[:, 0]
pre_hist_Al_azimuth = {}
for i, bin_edge in enumerate(azmiuth_bin_edges[:-1]):
    selected_indices = np.where((data_Al_relevant[:, 0] >= bin_edge) & (data_Al_relevant[:, 0] < azmiuth_bin_edges[i + 1]))[0]
    pre_hist_Al_azimuth[bin_edge] = data_Al_relevant[selected_indices, 2]

stds_Al_azimuth = [np.std(pre_hist_Al_azimuth[bin_edge]) for bin_edge in pre_hist_Al_azimuth.keys()]
stds_Al_azimuth = np.array(stds_Al_azimuth)

mean_variances_Al_azimuth = stds_Al_azimuth ** 2 / counts_Al_azimuth
plt.errorbar(azmiuth_bin_edges[:-1], [np.mean(pre_hist_Al_azimuth[bin_edge]) for bin_edge in pre_hist_Al_azimuth.keys()], yerr=np.sqrt(mean_variances_Al_azimuth), fmt='None', label="Al")
plt.show()

counts_O_azimuth = np.histogram(data_O_relevant[:, 0], bins=azmiuth_bin_edges)[0]

# New dict with lower bin edge as key and all values falling in the bin as data from data_Al_relevant[:, 0]
pre_hist_O_azimuth = {}
for i, bin_edge in enumerate(azmiuth_bin_edges[:-1]):
    selected_indices = np.where((data_O_relevant[:, 0] >= bin_edge) & (data_O_relevant[:, 0] < azmiuth_bin_edges[i + 1]))[0]
    pre_hist_O_azimuth[bin_edge] = data_O_relevant[selected_indices, 2]

stds_O_azimuth = [np.std(pre_hist_O_azimuth[bin_edge]) for bin_edge in pre_hist_O_azimuth.keys()]
stds_O_azimuth = np.array(stds_O_azimuth)

mean_variances_O_azimuth = stds_O_azimuth ** 2 / counts_O_azimuth
plt.errorbar(azmiuth_bin_edges[:-1], [np.mean(pre_hist_O_azimuth[bin_edge]) for bin_edge in pre_hist_O_azimuth.keys()], yerr=np.sqrt(mean_variances_O_azimuth), fmt='None', label="O")
plt.show()

counts_Al_zenith = np.histogram(data_Al_relevant[:, 1], bins=zenith_bin_edges)[0]

# New dict with lower bin edge as key and all values falling in the bin as data from data_Al_relevant[:, 0]
pre_hist_Al_zenith = {}
for i, bin_edge in enumerate(zenith_bin_edges[:-1]):
    selected_indices = np.where((data_Al_relevant[:, 1] >= bin_edge) & (data_Al_relevant[:, 1] < zenith_bin_edges[i + 1]))[0]
    pre_hist_Al_zenith[bin_edge] = data_Al_relevant[selected_indices, 2]

stds_Al_zenith = [np.std(pre_hist_Al_zenith[bin_edge]) for bin_edge in pre_hist_Al_zenith.keys()]
stds_Al_zenith = np.array(stds_Al_zenith)

mean_variances_Al_zenith = stds_Al_zenith ** 2 / counts_Al_zenith
plt.errorbar(zenith_bin_edges[:-1], [np.mean(pre_hist_Al_zenith[bin_edge]) for bin_edge in pre_hist_Al_zenith.keys()], yerr=np.sqrt(mean_variances_Al_zenith), fmt='None', label="O")
plt.show()

counts_O_zenith = np.histogram(data_O_relevant[:, 1], bins=zenith_bin_edges)[0]

# New dict with lower bin edge as key and all values falling in the bin as data from data_O_relevant[:, 0]
pre_hist_O_zenith = {}
for i, bin_edge in enumerate(zenith_bin_edges[:-1]):
    selected_indices = np.where((data_O_relevant[:, 1] >= bin_edge) & (data_O_relevant[:, 1] < zenith_bin_edges[i + 1]))[0]
    pre_hist_O_zenith[bin_edge] = data_O_relevant[selected_indices, 2]

stds_O_zenith = [np.std(pre_hist_O_zenith[bin_edge]) for bin_edge in pre_hist_O_zenith.keys()]
stds_O_zenith = np.array(stds_O_zenith)

mean_variances_O_zenith = stds_O_zenith ** 2 / counts_O_zenith
plt.errorbar(zenith_bin_edges[:-1], [np.mean(pre_hist_O_zenith[bin_edge]) for bin_edge in pre_hist_O_zenith.keys()], yerr=np.sqrt(mean_variances_O_zenith), fmt='None', label="O")
plt.show()

# Create fig and ax objects
fig = plt.figure(constrained_layout=True, dpi=300, figsize=(width * 2, height / 2))
gs = fig.add_gridspec(ncols=3, nrows=2, width_ratios=[1, 1, .3], height_ratios=[1, .5], wspace=0.1, hspace=0.1)
ax1 = fig.add_subplot(gs[0, 0], projection='mollweide')
ax2 = fig.add_subplot(gs[0, 1], projection='mollweide')

#ax3 = fig.add_subplot(gs[0, 2])

ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0:2])

ax4.fill_between(rad2deg(azmiuth_bin_edges), h_Al, step="post", color="#eb60e9", alpha=.2)
ax4.fill_between(rad2deg(azmiuth_bin_edges), h_O, step="post", color="#27004a", alpha=.2)

ax4.step(rad2deg(azmiuth_bin_edges), h_Al, label="Al", color="#eb60e9", where="post")
ax4.step(rad2deg(azmiuth_bin_edges), h_O, label="O", color="#27004a", where="post")
ax4.set_ylim(0, 15)
ax4.set_xlim(0, 360)
ax4.legend()
ax4.set_xlabel("Azimuth angle / °")
ax4.set_ylabel("Mean defect energy / eV")
# Halve the width of the subplot
pos = ax4.get_position()
pos.x0 = pos.x0 + 0.05
pos.x1 = pos.x1 - 0.05
ax4.set_position(pos)
# Error bars
ax4.errorbar(rad2deg(azmiuth_bin_edges[:-1]) + 3, [np.mean(pre_hist_Al_azimuth[bin_edge]) for bin_edge in pre_hist_Al_azimuth.keys()], yerr=np.sqrt(mean_variances_Al_azimuth), fmt='None', color="#eb60e9")
ax4.errorbar(rad2deg(azmiuth_bin_edges[:-1]) + 3, [np.mean(pre_hist_O_azimuth[bin_edge]) for bin_edge in pre_hist_O_azimuth.keys()], yerr=np.sqrt(mean_variances_O_azimuth), fmt='None', color="#27004a")

# Plot ax3, which is a marginalisation of the first two columns' y-values -> rotate by 90°
ax3.fill_betweenx(rad2deg(zenith_bin_edges) - 90, h_Al_zenith, step="post", color="#eb60e9", alpha=.2)
ax3.fill_betweenx(rad2deg(zenith_bin_edges) - 90, h_O_zenith, step="post", color="#27004a", alpha=.2)

ax3.step(np.roll(h_Al_zenith, 1), rad2deg(zenith_bin_edges) - 90, label="Al", color="#eb60e9", where="post")
ax3.step(np.roll(h_O_zenith, 1), rad2deg(zenith_bin_edges) - 90, label="O", color="#27004a", where="post")

# Error bars as wide as the bin width
ax3.errorbar([np.mean(pre_hist_Al_zenith[bin_edge]) for bin_edge in pre_hist_Al_zenith.keys()], rad2deg(zenith_bin_edges[:-1]) - 90 + 3, xerr=np.sqrt(mean_variances_Al_zenith), fmt='None', color="#eb60e9")
ax3.errorbar([np.mean(pre_hist_O_zenith[bin_edge]) for bin_edge in pre_hist_O_zenith.keys()], rad2deg(zenith_bin_edges[:-1]) - 90 + 3, xerr=np.sqrt(mean_variances_O_zenith), fmt='None', color="#27004a")

ax3.set_xlim(0, 15)
ax3.set_ylim(-90, 90)
# legend below the plot
ax3.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=1)
ax3.set_xlabel("Mean defect\nenergy / eV")
ax3.set_ylabel("Zenith angle / °")
# Plot the x labels on top, not on bottom (and ticks)
ax3.xaxis.tick_top()
ax3.xaxis.set_label_position('top')
# Rotate y axis label by 180°
ax3.yaxis.get_label().set_rotation(-90)
# Add padding
ax3.yaxis.labelpad = 15
# Halve the height of the subplot
pos = ax3.get_position()
pos.y1 = pos.y0 + 1 * (pos.y1 - pos.y0)
pos.x0 = pos.x0 + 0.12
pos.x1 = pos.x1 + 0.12
ax3.set_position(pos)

plot_mollweide(sing_ar_Al, 'Al-PKA_meanDefectEnergy-vs-direction_Molleweide', 'spring', ax=ax1)
plot_mollweide(sing_ar_O, 'O-PKA_meanDefectEnergy-vs-direction_Molleweide', 'gist_heat', ax=ax2)

fig.savefig('./Molleweide.png', bbox_inches='tight', dpi=300)
plt.show()