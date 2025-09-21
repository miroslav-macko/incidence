#!/bin/bash
#PBS -l select=1:ncpus=1:mem=8gb:scratch_local=8gb
#PBS -l walltime=95:59:59 
#PBS -j oe
#PBS -o /dev/null

PROGRAMSDIR=/storage/brno2/home/mireq/PROGRAMS
exec > ${PKAE_SETDIR}/LOGS/${PBS_ARRAY_INDEX}_${PBS_JOBID}.OUT 2>&1

# Print the date and time
echo "EXECUTION STARTED AT: $(date "+%d.%m.%Y %H:%M:%S")"

for ((i=0; i<JPB; i++))
do
	N=$((JPB*PBS_ARRAY_INDEX+i))

	echo "***************************************************************************************************************************************************"
	echo "***************************************************************************************************************************************************"
	echo "START OF SIMULATION - JOB NUMBER ${N}"
	echo "PKA: ${pkaS} with mass: ${mass} and knock on energy ${recE}"
	echo "${PBS_JOBID} is running on node `hostname -f` in a scratch directory ${SCRATCHDIR}"
	echo "***************************************************************************************************************************************************"
	echo "***************************************************************************************************************************************************"
	echo ""
	echo ""
	echo ""
	echo ""
	
	SAMPLEDIR=${PKAE_SETDIR}/${N}
	mkdir -p ${SAMPLEDIR}/python_scripts
	rnd_seed=${RANDOM}

	echo "Scratch: ${SCRATCHDIR}"
	echo "${PBS_JOBID} is running on node `hostname -f` in a scratch directory ${SCRATCHDIR}"
	# test if the scratch directory is set
	# if scratch directory is not set, issue error message and exit
	test -n "${SCRATCHDIR}" || { echo >&2 "Variable SCRATCHDIR is not set!"; exit 1; }

	cp ${BASEDIR}/python_scripts/analysis_single_file.py         ${SAMPLEDIR}/python_scripts
	cp ${BASEDIR}/python_scripts/create_hdf5_file.py             ${SAMPLEDIR}/python_scripts
	cp ${BASEDIR}/python_scripts/perform_analysis.py             ${SAMPLEDIR}/python_scripts
	cp ${BASEDIR}/python_scripts/sample_atom.py                  ${SAMPLEDIR}/python_scripts
	cp ${BASEDIR}/python_scripts/sample_uniform_sphere_angles.py ${SAMPLEDIR}/python_scripts

	cp ${BASEDIR}/lmp_data/*.in   ${SCRATCHDIR}/LMPS_CONFIG.in || { echo >&2 "Error while copying input LMPS_CONFIG.in!"; exit 2; }
	cp ${BASEDIR}/lmp_data/*.lmp  ${SCRATCHDIR}/CHARGE.lmp     || { echo >&2 "Error while copying input LMPS_CONFIG.in!"; exit 2; }
	cp ${BASEDIR}/python_scripts/create_hdf5_file.py ${SCRATCHDIR} || { echo >&2 "Error while copying create_hdf5_file.py!"; exit 2; }
	cp ${BASEDIR}/python_scripts/perform_analysis.py ${SCRATCHDIR} || { echo >&2 "Error while copying perform_analysis.py!"; exit 2; }
	cp ${BASEDIR}/python_scripts/sample_atom.py      ${SCRATCHDIR} || { echo >&2 "Error while copying sample_atom.py!"; exit 2; }

	echo "Contents of SCRATCHDIR after copying:"
	ls ${SCRATCHDIR}
	
		# Run python script sample_uniform_sphere_angles.py to sample random direction (python works natively on CLIP)
		# Store the printed output of the command (e.g. "[0.87234, 3.0012]" corresponding to [azimuth, zenith]) in two environment variables
    	echo "***************************************************************************************************************************************************"
		angles_string=$(python3 ${SAMPLEDIR}/python_scripts/sample_uniform_sphere_angles.py)
		azimuth=$(echo ${angles_string} | cut -d' ' -f1 | tr -d '[],')
		zenith=$(echo ${angles_string} | cut -d' ' -f2 | tr -d '[],')
		echo "Chosen azimuth ${azimuth} and zenith ${zenith}"
		echo "***************************************************************************************************************************************************"
		echo ""

		## Run python script sample_atom.py to sample randomly an atom position with the unit cell
		## Store the printed output of the command (e.g. "Random Al position: x=0.000000000000 y=0.000000000000 z=1.920929472000") in environmental variables
		echo "***************************************************************************************************************************************************"
		atom_position=$(python3 ${SAMPLEDIR}/python_scripts/sample_atom.py -l ${SCRATCHDIR}/CHARGE.lmp -a ${pkaS})
		posX=$(echo ${atom_position} | grep -oP "(?<=x=)[\\d\\.-]+")
		posY=$(echo ${atom_position} | grep -oP "(?<=y=)[\\d\\.-]+")
		posZ=$(echo ${atom_position} | grep -oP "(?<=z=)[\\d\\.-]+")
		mass=$(echo ${atom_position} | grep -oP "(?<=m=)[\\d\\.-]+")
		echo "Chosen ${pkaS} with mass ${mass} and knock on energy ${recE} at position (${posX}, ${posY}, ${posZ}) as PKA."
		echo "***************************************************************************************************************************************************"
		echo ""

	export PYTHONPATH=${PROGRAMSDIR}/H5PY:${PROGRAMSDIR}/LAMMPS-LOGFILE:${PROGRAMSDIR}/OVITO

	# Enter SCRATCHDIR and perform simulation 
	cd ${SCRATCHDIR}

	# Create the PKA HDF5 file
	python3 create_hdf5_file.py ${recE} ${azimuth} ${zenith} ${pkaS} ${posX} ${posY} ${posZ}
	mpirun -np 1 ${PROGRAMSDIR}/LAMMPS/install/bin/lmp -in LMPS_CONFIG.in \
														-v rnseed ${rnd_seed} \
														-v auxPath ${BASEDIR}/lmp_data \
														-v recEnergy ${recE} \
														-v azimuth ${azimuth} \
														-v zenith ${zenith} \
														-v pkaX ${posX} \
														-v pkaY ${posY} \
														-v pkaZ  ${posZ} \
														-v pkaM ${mass}
	python3 perform_analysis.py

	cp log.lammps *.hdf5 ${SAMPLEDIR}
	#mkdir -p ${SAMPLEDIR}/dumps
	#cp dump.PKA* ${SAMPLEDIR}/dumps

	# clean the SCRATCH directory
	clean_scratch

	# At the end of the job, capture memory usage stats
	echo "Job Resource Usage:"
	qstat -f ${PBS_JOBID} | grep "resources_used"

done

# Print the date and time
	echo "EXECUTION ENDED AT: $(date "+%d.%m.%Y %H:%M:%S")"
	echo ""