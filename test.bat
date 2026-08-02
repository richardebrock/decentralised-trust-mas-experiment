for /L %%i in (1, 1, 10) do (
    echo Running iteration %%i
    python run.py --steps 1000 --consensus 0 --strikes 0 --badrobot 1 --brokencharger 0 --seed 21640 --csvfilename test.csv
)

