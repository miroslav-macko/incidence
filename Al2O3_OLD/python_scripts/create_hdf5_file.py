#!/usr/bin/env python3
# Script that takes the energy, azimuth angle, and zenith angle and creates a HDF5 file with these 3 attributes.

import h5py
import sys

if __name__ == "__main__":
    # Create a HDF5 file
    f = h5py.File("PKA.hdf5", "w")

    # Get arguments from the command line, raise error if unexpected arguments
    if len(sys.argv) == 8:
        energy = float(sys.argv[1])
        azimuth = float(sys.argv[2])
        zenith = float(sys.argv[3])
        pkaAtom = sys.argv[4]
        pkaX = float(sys.argv[5])
        pkaY = float(sys.argv[6])
        pkaZ = float(sys.argv[7])
    else:
        raise ValueError("Unexpected number of arguments")

    # Set the attributes
    f.attrs["energy"] = energy
    f.attrs["azimuth"] = azimuth
    f.attrs["zenith"] = zenith
    f.attrs["pkaAtom"] = pkaAtom
    f.attrs["pkaX"] = pkaX
    f.attrs["pkaY"] = pkaY
    f.attrs["pkaZ"] = pkaZ

    # Close the file
    f.close()