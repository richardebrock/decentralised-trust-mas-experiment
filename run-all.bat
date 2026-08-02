for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 0 --badrobot 0 --brokencharger 0 --seed 21640 --csvfilename baseline.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 0 --badrobot 1 --brokencharger 0 --seed 21640 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 1 --badrobot 1 --brokencharger 0 --seed 21641 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 3 --badrobot 1 --brokencharger 0 --seed 21642 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 5 --badrobot 1 --brokencharger 0 --seed 21643 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 0 --badrobot 1 --brokencharger 0 --seed 21644 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 0 --badrobot 1 --brokencharger 0 --seed 21645 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 0 --badrobot 1 --brokencharger 0 --seed 21646 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 1 --badrobot 1 --brokencharger 0 --seed 21647 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 3 --badrobot 1 --brokencharger 0 --seed 21648 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 5 --badrobot 1 --brokencharger 0 --seed 21648 --csvfilenbotame bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 1 --badrobot 1 --brokencharger 0 --seed 21650 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 3 --badrobot 1 --brokencharger 0 --seed 21651 --csvfilename bad_robot.csv
)

    echo Running iteration %%i
for /L %%i in (1, 1, 10) do (
    python run.py --steps 1000 --consensus 3 --strikes 5 --badrobot 1 --brokencharger 0 --seed 21652 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 1 --badrobot 1 --brokencharger 0 --seed 21653 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 3 --badrobot 1 --brokencharger 0 --seed 21654 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 5 --badrobot 1 --brokencharger 0 --seed 21655 --csvfilename bad_robot.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 0 --badrobot 0 --brokencharger 1 --seed 21640 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 1 --badrobot 0 --brokencharger 1 --seed 21641 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 3 --badrobot 0 --brokencharger 1 --seed 21642 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 5 --badrobot 0 --brokencharger 1 --seed 21643 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 0 --badrobot 0 --brokencharger 1 --seed 21644 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 0 --badrobot 0 --brokencharger 1 --seed 21645 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 0 --badrobot 0 --brokencharger 1 --seed 21646 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 1 --badrobot 0 --brokencharger 1 --seed 21647 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 3 --badrobot 0 --brokencharger 1 --seed 21648 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 1 --strikes 5 --badrobot 0 --brokencharger 1 --seed 21649 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 1 --badrobot 0 --brokencharger 1 --seed 21650 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 3 --strikes 3 --badrobot 0 --brokencharger 1 --seed 21651 --csvfilename broken_charger.csv
)

    echo Running iteration %%i
for /L %%i in (1, 1, 10) do (
    python run.py --steps 1000 --consensus 3 --strikes 5 --badrobot 0 --brokencharger 1 --seed 21652 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 1 --badrobot 0 --brokencharger 1 --seed 21653 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 3 --badrobot 0 --brokencharger 1 --seed 21654 --csvfilename broken_charger.csv
)

for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 5 --strikes 5 --badrobot 0 --brokencharger 1 --seed 21655 --csvfilename broken_charger.csv
)
