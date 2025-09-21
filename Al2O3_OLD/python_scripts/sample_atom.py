#!/usr/bin/env python3
# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:light
#     text_representation:
#       extension: .py
#       format_name: light
#       format_version: '1.5'
#       jupytext_version: 1.15.2
#   kernelspec:
#     display_name: Python 3 (ipykernel)
#     language: python
#     name: python3
# ---

# Python script to randomly sample an atom from a crystal lattice defined in a LMP file


## Handling of command line arguments
import argparse
# Initialize parser
parser = argparse.ArgumentParser(prog="Atom Sampler", description="Samples randomly an atom from a crystal lattice defined in a LMP file.")

# Adding optional argument
# Use default values and made the arguments _not_ required, so that it can be also run as Jupyter notebook 
parser.add_argument("-l", "--lmpFile", help = "LMP file with the crystal lattice defintion", default="./Al2O3_charge.lmp")
parser.add_argument("-a", "--atom", help = "Name of the atom species for which the position should be sampled", default="Al")

# Read arguments from command line, ignore unknown arguments
args, unknown = parser.parse_known_args()

if args.lmpFile:
    print("LMP file:.... %s" % args.lmpFile)
if args.atom:
    print("Atom species: %s" % args.atom)


# +
## Parse the lmp file to get the atom positions
file = open(args.lmpFile,mode="r")
#print(file.read())
from enum import Enum
class SectionType(Enum):
    UNDEFINED = 0
    MASSES = 1
    ATOMS = 2

section = SectionType.UNDEFINED
atomIDs = {}
atomMasses = {}
atomPos = {}
for i, line in enumerate(file):
    #Remove leading/traling whitespace as the may confuse the parsing logic
    line = line.strip()
    #print(i, line)
    #Check if the "Mass" section starts
    if "Masses" in line:
        section = SectionType.MASSES
        #print("-> start section", section)
        #No need to parse this very beginning of the section, so move on
        continue
    #Check if the "Atoms" section starts
    if "Atoms" in line:
        section = SectionType.ATOMS
        #print("-> start section", section)
        #No need to parse this very beginning of the section, so move on
        continue
    #Parse the "Mass" section if the lines is not empty
    if section == SectionType.MASSES and line != "":
        #print("  -> line |", line, "|")
        #Tokenize the line: first element is the atom ID, second is its mass, fourth element is the atom name
        words = line.split()
        #print(words)
        atomID = words[0]
        atomMass = words[1]#in atom mass units u (equal to Dalton Da)
        atomName = words[3]
        #print(atomID, " -> " , atomName)
        atomIDs[atomName] = atomID
        atomPos[atomID] = [] #Initialize value for given key with empty list
        atomMasses[atomID] = atomMass
    if section == SectionType.ATOMS and line != "":
        #print("  -> line |", line, "|")
        #Tokenize the line: thrid element is the atom ID, 5th is x, 6th is y, and 7th is z
        words = line.split()
        #print(words)
        atomID = words[2]
        pos = {"x": words[4],
               "y": words[5],
               "z": words[6]}#in Angströms A
        #Append current position to list of positions for atomID
        atomPos[atomID].append(pos)
        #print("type: ", atomID, " pos=(", pos["x"], ", ", pos["y"], ", ", pos["z"], ")")

#Doing some nice printout
import json
#print("List of atom species and their IDs")
#print(json.dumps(atomIDs, indent = 4))
#print("List of atom mass for each atom species")
#print(json.dumps(atomMasses, indent = 4))
#print("List of atom positions for each atom species")
#print(json.dumps(atomPos, indent = 4))

# +
## Select a random postion
#Check if we have ID data for the given atom species
if (args.atom not in atomIDs):
    #If not raise an exception and close program (if exception is not catched)
    raise SystemExit("Do not recognize atom species " + args.atom)
myAtomID = atomIDs[args.atom]
#Check if we have position data for the given atom species
if (myAtomID not in atomPos):
    #If not raise an exception and close program (if exception is not catched)
    raise SystemExit("Do not have positions for atom species " + args.atom + " / " + myAtomID)
print("Select random position for atom type: ", args.atom, " / ", myAtomID)

#Get list of positions for given atom species
listOfAtomPos = atomPos[myAtomID]
#Sample a random index within the boundaries of the list of positions
import random
rndPosIndex = random.randint(0, len(listOfAtomPos)-1)
#Finally, get the position at the random index
rndPos = listOfAtomPos[rndPosIndex]
print("Random "+args.atom+" m="+atomMasses[myAtomID]+"u position: x="+rndPos["x"]+"A y="+rndPos["y"]+"A z="+rndPos["z"]+"A")