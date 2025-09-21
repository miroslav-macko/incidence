#!/usr/bin/env python3
# Small script that prints a pair (azimuth, zenith) of random angles for a uniform distribution on a sphere.

import numpy as np


def sample_spherical(ndim=3):
    vec = np.random.randn(ndim)
    vec /= np.linalg.norm(vec, axis=0)
    return vec


def point_to_angles(vec):
    azimuth = np.arctan2(vec[1], vec[0])
    # Negative azimuth -> +2pi
    if azimuth < 0:
        azimuth += 2 * np.pi
    zenith = np.arccos(vec[2])
    return [float(azimuth), float(zenith)]


def sample_spherical_angles():
    vec = sample_spherical()
    return point_to_angles(vec)


angles = sample_spherical_angles()
print(angles)

# The code below is just used for verification and plotting, for now commented out
# # sample 100 points and draw them on a sphere
# import matplotlib.pyplot as plt
# from mpl_toolkits.mplot3d import Axes3D
#
# fig = plt.figure()
# ax = fig.add_subplot(111, projection="3d", aspect="equal")
#
# for _ in range(100):
#    vec = sample_spherical()
#    ax.scatter(vec[0], vec[1], vec[2], color="b", zorder=10)
#
# # draw a sphere
# u, v = np.mgrid[0:2*np.pi:20j, 0:np.pi:10j]
# x = np.cos(u)*np.sin(v)
# y = np.sin(u)*np.sin(v)
# z = np.cos(v)
# ax.plot_wireframe(x, y, z, color='k', rstride=1, cstride=1)
#
# # save the figure
# plt.savefig("uniform_sphere.png")
#
# # Plot the azimuth and zenith angles
# azimuths = []
# zeniths = []
# for _ in range(1000):
#    azimuth, zenith = sample_spherical_angles()
#    azimuths.append(azimuth)
#    zeniths.append(zenith)
#
# fig, ax = plt.subplots(1, 2, figsize=(10, 5))
# ax[0].hist(azimuths, bins=20)
# ax[0].set_xlabel("Azimuth angle")
# ax[0].set_ylabel("Counts")
# ax[1].hist(zeniths, bins=20)
# ax[1].set_xlabel("Zenith angle")
# ax[1].set_ylabel("Counts")
# plt.savefig("uniform_sphere_angles.png")