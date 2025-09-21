#!/bin/bash

#The range of the simulation array
START=0
END=49
JPB=100 #JPB -> JOBS PER BATCH -> THE MANAGER PERFORMS (END-START)*JPB JOBS ALL TOGETHER
CONFIGURATION=Al2O3_OLD

BASEDIR=/storage/brno2/home/mireq/incidence/simulations/MIROS_CODE/${CONFIGURATION}

pkaS=O	

for recE in {10..530..20}
do
     echo "******************************************************************************"
     echo "Sending simulation with PKA species: ${pkaS} at recoil energy: ${recE} eV"
     echo "******************************************************************************"
     echo ""

     PKAE_SETDIR=${BASEDIR}/DATA/${pkaS}_${recE}
     mkdir -p ${PKAE_SETDIR}/LOGS

     cp ${BASEDIR}/python_scripts/PKA_directional_dependency.py ${BASEDIR}/DATA/
     cp ${BASEDIR}/python_scripts/merge_hdf5_files.py ${PKAE_SETDIR}/

     qsub -N ${pkaS}${recE}_${CONFIGURATION} \
          -J ${START}-${END} \
          -v pkaS=${pkaS},recE=${recE},BASEDIR=${BASEDIR},PKAE_SETDIR=${PKAE_SETDIR},JPB=${JPB} one_job.sh
done