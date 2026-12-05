"""Settings of the competition, shared by the server, the sample client and the dashboard. The server and every client
must use the same values."""

BASE_POSITION = (14000, 14000) # where every hiker starts; each mountain is rotated at random around this point
MOUNTAIN_RADIUS = 23000 # radius of the disc the mountain covers, centred on (0, 0); hikers outside are disqualified
MAX_SPEED = 50 # the most a hiker can walk in one minute
VISUAL_RADIUS = 50 # a hiker this close to the flag has reached the summit
