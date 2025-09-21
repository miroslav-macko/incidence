#!/bin/bash

#The range of the simulation array

CONFIGURATION=Al2O3_OLD

BASEDIR=/storage/brno2/home/mireq/incidence/simulations/MIROS_CODE/${CONFIGURATION}
PROGRAMSDIR=/storage/brno2/home/mireq/PROGRAMS

pkaS=O	

export PYTHONPATH=${PROGRAMSDIR}/H5PY:${PROGRAMSDIR}/LAMMPS-LOGFILE:${PROGRAMSDIR}/OVITO

for recE in {10..10..20}
do
     echo "******************************************************************************"
     echo "Merging simulation with PKA species: ${pkaS} at recoil energy: ${recE} eV"
     echo "******************************************************************************"
     echo ""

     PKAE_SETDIR=${BASEDIR}/DATA/${pkaS}_${recE}
     cd $PKAE_SETDIR

     python3 merge_hdf5_files.py
done