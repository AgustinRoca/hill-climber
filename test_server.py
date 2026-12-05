import time
import threading

from communication.client.client import MountainClient
from communication.server.server import MountainServer
from communication.server.mountain.easy_mountain import EasyMountain
from communication.server.mountain.mccormick_mountain import McCormickMountain
from communication.server.mountain.mishra_mountain import MishraBirdMountain
from communication.server.mountain.rastrigin_mountain import RastriginMountain
from communication.server.mountain.ackley_mountain import AckleyMountain
from communication.server.mountain.easom_mountain import EasomMountain
from communication.server.mountain.sinosidal_mountain import SinosidalMountain
from communication.server.mountain.abstract.mountain import Mountain
from communication.util.logger import logger
from communication.util.constants import BASE_POSITION, MOUNTAIN_RADIUS, MAX_SPEED, VISUAL_RADIUS

def main():
    i = 0
    thread = None
    while True:
        if thread:
            thread.join()
        print('Ctrl + C now or server will restart in 5 seconds')
        try:
            time.sleep(5)
        except KeyboardInterrupt:
            break

        ip = 'localhost'
        port = 8080
        thread = threading.Thread(target = finish_registration, args=(ip, port))
        mountains = [EasyMountain, McCormickMountain, MishraBirdMountain, RastriginMountain, AckleyMountain, EasomMountain, SinosidalMountain]

        mountain = mountains[i % len(mountains)](VISUAL_RADIUS, MOUNTAIN_RADIUS)
        logger.info(f"Current mountain: {str(mountain).split(' ')[0].split('.')[-1]}")
        logger.info(f"Flag: {mountain.flag}")
        server = MountainServer(mountain, BASE_POSITION, MAX_SPEED, ip, port)
        # graph_mountain(mountain)
        thread.start()
        server.start()
        i += 1

def finish_registration(ip, port):
    client = MountainClient(ip, port)
    time.sleep(0.1)
    logger.info('In 30 seconds, registration will be finished')
    start_time = time.time()
    try:
        while time.time() - start_time < 30 and client.is_registering_teams():
            time.sleep(0.01)
        if client.is_registering_teams():
            client.finish_registration()
    except (ConnectionRefusedError, ConnectionResetError):
        return

def graph_mountain(mountain: Mountain):
    from matplotlib import cbook
    from matplotlib import cm
    from matplotlib.colors import LightSource
    import matplotlib.pyplot as plt
    import numpy as np

    # Load and format data
    
    nrows, ncols = (100, 100)
    xs = np.linspace(-MOUNTAIN_RADIUS, MOUNTAIN_RADIUS, ncols)
    ys = np.linspace(-MOUNTAIN_RADIUS, MOUNTAIN_RADIUS, nrows)
    zs = np.zeros((nrows, ncols))
    for i,y in enumerate(ys):
        for j,x in enumerate(xs):
            if not mountain.is_out_of_bounds(x, y):
                zs[i,j] = mountain.get_height(x, y)
    xs, ys = np.meshgrid(xs, ys)

    # Set up plot
    fig, ax = plt.subplots(subplot_kw=dict(projection='3d'))
    ls = LightSource(270, 45)
    # To use a custom hillshading mode, override the built-in shading and pass
    # in the rgb colors of the shaded surface calculated from "shade".
    rgb = ls.shade(zs, cmap=cm.gist_earth, vert_exag=0.1, blend_mode='soft')
    surf = ax.plot_surface(xs, ys, zs, rstride=1, cstride=1, facecolors=rgb,
                        linewidth=0, antialiased=False, shade=False)

    offset = 0
    ax.scatter([BASE_POSITION[0]], [BASE_POSITION[1]], [mountain.get_height(*BASE_POSITION) + offset])
    ax.scatter([mountain.flag[0]], [mountain.flag[1]], [mountain.get_height(mountain.flag[0], mountain.flag[1]) + offset])

    # surf = ax.plot_surface(xs, ys, zs, edgecolor='royalblue', lw=0.5, rstride=8, cstride=8, alpha=0.3)

    plt.show()

if __name__ == '__main__':
    main()