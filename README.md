# hill-climber

Sample code for Computational Thinking course hands-on project (2023 fall semester). The code creates a server-client
game where the server generates a random mountain and the client tries to find its summit using a predefined algorithm.
Also a simple dashboard is provided to visualize the game.

## Disclaimer

This code was made as a proof of concept for a hands-on project in a course. It is not meant to be a full-fledged game.
The code is not optimized for performance, and it is not guaranteed to be bug-free.

## MacOS

MacOS has issues with `matplotlib` and `tkinter` right now. If you want to see the game board, you can run the game on a
different OS, or try to run it in a notebook.

## Running

Use Python 3.11 (`.python-version`) with tkinter available.

```bash
pip install -r requirements.txt
python test_server.py    # serves a new mountain on localhost:8080, cycling through the 7 in communication/server/mountain/
python test_client.py    # in another terminal: registers 10 sample teams and climbs
python dashboard.py      # optional: live plots of the hikers, once registration has closed
```

Student strategies go in `competition/hiker.py`, next to the sample ones (`local_max_with_reset`, `towards_random_point`
and `spiral`). Start the dashboard after registration closes: it only plots the teams registered when it starts.

## How the game works

- The mountain covers a disc of radius 23,000 centred on (0, 0), and every hiker starts at the base, (14,000, 14,000).
  The mountain is rotated at random around the base, so the summit's direction changes every game but its distance
  from the base doesn't.
- Teams register in the first 30 seconds, with a name and the names of their hikers. A name that is already taken is
  refused.
- Each turn is one minute of the competition. Every team sends a direction (in radians) and a speed (from 0 to 50) for
  each of its hikers that hasn't reached the summit. The hikers move once every team has sent its directions, or after
  5 seconds.
- A hiker that gets within 50 of the flag has reached the summit: `cima` becomes true, and it stops moving.
- A team that doesn't send its directions in time is disqualified, and so is a hiker missing from them or one that
  leaves the disc.
- The competition ends when every hiker left has reached the summit, or after a week (10,080 minutes). The server logs
  how many minutes each hiker took.
- For each hiker, `get_data` gives `x`, `y`, the height `z`, the slope there (`inclinacion_x` and `inclinacion_y`: how
  much `z` changes per metre along x and along y, so together they point uphill) and `cima`.

These settings (the base, the radius, the maximum speed and the distance to the flag) are in
`communication/util/constants.py`, which the server, the sample client and the dashboard all use.

## Mountains

`test_server.py` cycles through these 7 mountains, each made from an optimization test function (the code is in
`communication/server/mountain/`):

| Easy (Booth) | McCormick | Mishra's Bird | Rastrigin |
|:---:|:---:|:---:|:---:|
| ![Easy](images/easy.png) | ![McCormick](images/mccormick.png) | ![Mishra's Bird](images/mishra_bird.png) | ![Rastrigin](images/rastrigin.png) |
| **Ackley** | **Easom** | **Sinusoidal** | |
| ![Ackley](images/ackley.png) | ![Easom](images/easom.png) | ![Sinusoidal](images/sinosidal.png) | |

## License

[MIT](LICENSE)
