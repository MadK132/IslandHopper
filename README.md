# Island Hopper

Is it true that an aircraft with the range of 1,500 km will actually be able to travel from Milan Malpensa to Sydney? Island Hopper compares two routes between the same airports. Breadth-first search (BFS) finds the fewest intermediate stops. Dijkstra's algorithm finds the shortest total travel time, including refuelling and customs. A separate search finds the farthest airport reachable from the departure point with up to 10 intermediate stops.

Our program uses airport coordinates and country codes available from [data/airports.csv](data/airports.csv). It connects medium and large airports whose great circle distance is less than the range of aircraft. Default setting for our code takes the speed of the aircraft to be 500 km/h and time for refueling and customs clearance at each airport to be one hour. [OurAirports dataset](https://ourairports.com/data/)

## Set up

Open PowerShell in the repository root (the folder containing `app.py`). The project uses Python 3.14 on Windows. Create a virtual environment and install the dependencies once.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the Streamlit app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal. Choose the airports, aircraft range and customs time in the sidebar, then select **Calculate routes**. The **Route comparison** tab shows both routes on a map. The **Farthest airport** tab uses the stop limit set in the sidebar.

## Run the Jupyter notebook

```powershell
.\.venv\Scripts\python.exe -m jupyterlab notebooks/island-hopper.ipynb
```

Select the Python kernel from the project environment and choose **Run → Run All Cells** to reproduce the Milan–Sydney analysis.
