# Decentralised trust propagation in LLM-based multi-agent systems: An experimental evaluation

Using Python and the Mesa framework, this project simulates a fleet environment. This experiment aims to empirically determine the relationship between the propagation speed of trust revocation and two competing operational outcomes within a simulated adversarial agentic fleet: containment of the threat and false isolation for agent incorrectly classified as threats.

For more information, refer to Chapter 3 Methodology in my dissertation "Decentralised trust propagation in LLM-based multi-agent systems: An experimental evaluation".

## Installation

This expirement was developed and tested on a Windows 10 workstation, it has not been tested on Linux but in theory it should work without issue however the batch files cannot be used.

1. Open a command / terminal window
2. Create a new Python environment
3. Change directory to the `simulation` folder.
4. Install the required modules using the command

|Windows|Linux|
|-------|-----|
|`pip install -r requirements.txt`|`pip3 install -r requirements.txt`|

## Running the simulation

There are two ways to run the simulation:

### 1. Scripted command line run of simulation for each consensus and maximum trust configuration 

From a command window / terminal, execute:

|Windows|Linux|
|-------|-----|
|`run_all_simulations.bat`|`chmod +x run_all_simulations.sh` <br>`./run_all_simulations.sh`|

Press Ctrl+C to stop this simulation at any time. Results are written to a sub-directory of the project root folder title `output`. This folder will be created if it does not already exist. It is advisable to delete all files in the `output` folder if the scripts are being re-run.

### 2. Interactive visualisation of a single simulation with adjustable configuration

From a command window / terminal, execute:

|Windows|Linux|
|-------|-----|
|`visualise.bat`|`chmod +x visualise.sh` <br>`./visualise.sh`|

The script will open a browser window and navigate to the simulation user interface.

**Note** Some notes on using the interactive visualisation. If you adjust any of the simulation variables, you must click `Reset` before you click `Start`, in order for the changes to be applied.

### 3. Generating graphs

To generate graphs, from a command window / terminal, execute:

|Windows|Linux|
|-------|-----|
|`cd graphs`<br>`python db_import.py`<br>`generate_graphs.bat`|`cd graphs`<br>`python3 db_import.py`<br>`chmod +x generate_graphs.sh` <br>`./generate_graphs.sh`|

The generated graph image files will be located in a sub-directory of the project root folder title `output`.