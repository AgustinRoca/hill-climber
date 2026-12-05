import time
import threading
from tkinter import *
import matplotlib
matplotlib.use("TkAgg")
import signal
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import mpl_toolkits.mplot3d.axes3d as p3
import numpy as np

from communication.client.client import MountainClient
from communication.util.constants import MOUNTAIN_RADIUS


class Dashboard:
    def __init__(self, client: MountainClient):
        self.quitting = False
        self.root = Tk()
        self.root.title("Dashboard")
        signal.signal(signal.SIGINT, lambda x, y: self.stop())
        tk_check = lambda: self.root.after(500, tk_check)
        self.root.after(500, tk_check)
        self.root.bind_all("<Control-c>", lambda e: self.stop())
        
        self.client = client
        self.data = client.get_data()

        self.time_step = 500 # ms
        self.animations = [] # for animations to stay alive in memory
        self.figsize = (4.5, 3)
        self.mountain_radius = MOUNTAIN_RADIUS
        self.frames = []
        
        self.frames.append(LabelFrame(self.root, text="Heights of hikers through time", padx=5, pady=5))
        self.frames[0].grid(row=0, column=0, padx=10, pady=10)
        self.plot_heights(self.frames[0])
        
        self.frames.append(LabelFrame(self.root, text="Skyview of hikers trajectories", padx=5, pady=5))
        self.frames[1].grid(row=0, column=1, padx=10, pady=10)
        self.plot_xy(self.frames[1])
        
        self.frames.append(LabelFrame(self.root, text="Mountain", padx=5, pady=5))
        self.frames[2].grid(row=1, column=0, padx=10, pady=10)
        self.plot_mountain(self.frames[2], grid_size=20) 

        self.frames.append(LabelFrame(self.root, text="Radar", padx=5, pady=5))
        self.frames[3].grid(row=1, column=1, padx=10, pady=10)
        self.plot_radar(self.frames[3])

        self.root.protocol("WM_DELETE_WINDOW", self.stop)

    def plot_heights(self, frame):
        fig, ax = plt.subplots(figsize=self.figsize)
        plt.subplots_adjust(left=0.2, right=0.75, bottom=0.15)
        ax.set_xlabel('Seconds')
        lines = {team: {hiker: ax.plot([], [], label=f'{team} - {hiker}')[0] for hiker in self.data[team]} for team in self.data}
        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))
        start = time.time()
        x_data = {team: {hiker: [] for hiker in self.data[team]} for team in self.data}
        y_data = {team: {hiker: [] for hiker in self.data[team]} for team in self.data}

        def animate(i):
            now = time.time() - start
            for team in self.data:
                if team not in lines:
                    continue # registered after the dashboard started
                for hiker in self.data[team]:
                    x_data[team][hiker].append(now)
                    y_data[team][hiker].append(self.data[team][hiker]['z'])
                    lines[team][hiker].set_data(x_data[team][hiker], y_data[team][hiker])
            # The axes follow the data: each mountain has its own range of heights
            ax.relim()
            ax.autoscale_view()
            return [line for hikers in lines.values() for line in hikers.values()]

        self.animations.append(FuncAnimation(fig, func=animate, interval=self.time_step, blit=False))

        canvas = FigureCanvasTkAgg(fig, frame)
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas._tkcanvas.pack()

    def plot_xy(self, frame):
        fig, ax = plt.subplots(figsize=self.figsize)
        plt.subplots_adjust(left=0.2, right=0.75)
        ax.set_xlim(-self.mountain_radius, self.mountain_radius)
        ax.set_ylim(-self.mountain_radius, self.mountain_radius)
        lines = {team :{hiker: ax.plot(0,0, label=f'{team} - {hiker}')[0] for hiker in self.data[team]} for team in self.data}
        circle = plt.Circle((0, 0), self.mountain_radius, color='k', ls='--', fill=False)
        ax.add_patch(circle)
        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))
        
        x_data = {team: {hiker: [] for hiker in self.data[team]} for team in self.data}
        y_data = {team: {hiker: [] for hiker in self.data[team]} for team in self.data}

        def animate(i):
            vals = []
            for team in self.data:
                if team not in lines:
                    continue # registered after the dashboard started
                for hiker in self.data[team]:
                    hiker_data = self.data[team][hiker]
                    x_data[team][hiker].append(hiker_data['x'])
                    y_data[team][hiker].append(hiker_data['y'])
                    lines[team][hiker].set_xdata(x_data[team][hiker])
                    lines[team][hiker].set_ydata(y_data[team][hiker])
                    vals.append(lines[team][hiker])
            return vals


        self.animations.append(FuncAnimation(fig, func=animate, interval=self.time_step, blit=True))

        canvas = FigureCanvasTkAgg(fig, frame)
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas._tkcanvas.pack()

    def plot_mountain(self, frame, grid_size=10):

        fig = plt.figure(figsize=self.figsize)
        plt.subplots_adjust(left=0.15, right=0.75)
        ax = p3.Axes3D(fig, auto_add_to_figure=False)
        fig.add_axes(ax)
        my_cmap = plt.get_cmap("terrain")
        scale = {} # the lowest and highest average height so far, which the colours go between
        heights = {}
        bar_width = (self.mountain_radius*2) // grid_size
        bar_height = (self.mountain_radius*2) // grid_size
        for i in range(-self.mountain_radius, self.mountain_radius+1, bar_width):
            for j in range(-self.mountain_radius, self.mountain_radius+1, bar_height):
                heights[(i, j)] = {'sum': 0, 'count': 0}

        # add bars
        bars = {}
        for i in range(-self.mountain_radius, self.mountain_radius+1, bar_width):
            for j in range(-self.mountain_radius, self.mountain_radius+1, bar_height):
                bars[(i,j)] = ax.bar3d(i, j, 0, bar_width, bar_height, 0, color=my_cmap(0))

        def draw_bar(cell):
            avg_height = heights[cell]['sum']/heights[cell]['count']
            low, high = scale['low'], scale['high']
            colour = my_cmap((avg_height - low) / (high - low) if high > low else 0.5)
            bars[cell].remove() # replace the cell's bar, or old bars pile up and every redraw gets slower
            bars[cell] = ax.bar3d(cell[0], cell[1], 0, bar_width, bar_height, avg_height, color=colour)

        def update_bars(num, bars):
            cells = set()
            for team in self.data:
                for hiker in self.data[team]:

                    # get position in grid
                    i = (self.data[team][hiker]['x'] + self.mountain_radius) // bar_width * bar_width - self.mountain_radius
                    j = (self.data[team][hiker]['y'] + self.mountain_radius) // bar_height * bar_height - self.mountain_radius
                    if (i,j) not in heights:
                        continue # outside the grid

                    heights[(i,j)]['sum'] += self.data[team][hiker]['z']
                    heights[(i,j)]['count'] += 1
                    cells.add((i,j))

            averages = [h['sum']/h['count'] for h in heights.values() if h['count']]
            if not averages:
                return bars.values()
            # Each mountain has its own range of heights, so the colours go from the lowest bar to the highest one.
            # When that range changes, every bar drawn so far gets its colour again.
            if (min(averages), max(averages)) != (scale.get('low'), scale.get('high')):
                scale['low'], scale['high'] = min(averages), max(averages)
                cells = {cell for cell in heights if heights[cell]['count']}
            for cell in cells:
                draw_bar(cell)
            return bars.values()
        
        self.animations.append(FuncAnimation(fig, update_bars, 20, fargs=[bars], interval=self.time_step, blit=False))

        canvas = FigureCanvasTkAgg(fig, frame)
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas._tkcanvas.pack()

    def plot_radar(self, frame):
        fig, ax = plt.subplots(figsize=self.figsize)
        plt.subplots_adjust(left=0.2, right=0.75)
        ax.set_xlim(-self.mountain_radius, self.mountain_radius)
        ax.set_ylim(-self.mountain_radius, self.mountain_radius)
        scats = {}
        for team in self.data:
            xs = []
            ys = []
            for hiker in self.data[team]:
                x = self.data[team][hiker]['x']
                y = self.data[team][hiker]['y']
                xs.append(x)
                ys.append(y)
            scats[team] = ax.scatter(xs, ys, s=5, label=team)
        circle = plt.Circle((0, 0), self.mountain_radius, color='k', ls='--', fill=False)
        ax.add_patch(circle)
        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))

        def update(i):
            for team in scats: # the teams registered when the dashboard started
                xs = []
                ys = []
                for hiker in self.data.get(team, {}): # a disqualified team is no longer in the data
                    x = self.data[team][hiker]['x']
                    y = self.data[team][hiker]['y']
                    xs.append(x)
                    ys.append(y)
                scats[team].set_offsets(list(zip(xs,ys)) or np.empty((0, 2)))
            return scats.values()

        self.animations.append(FuncAnimation(fig, update, interval=self.time_step, blit=True))

        canvas = FigureCanvasTkAgg(fig, frame)
        toolbar = NavigationToolbar2Tk(canvas, frame)
        toolbar.update()
        canvas._tkcanvas.pack()

    def start(self):
        t = threading.Thread(target=self.update_data)
        t.start()
        self.root.mainloop()  

    def update_data(self):
        try:
            while not self.client.is_over() and not self.quitting:
                self.data = self.client.get_data()
                time.sleep(self.time_step/1000)
        except ConnectionRefusedError:
            pass

    def stop(self):
        self.quitting = True
        self.root.quit()

if __name__ == "__main__":
    # client = MountainClient('10.42.0.1', 8888)
    # client = MountainClient('172.16.0.219', 8888)
    client = MountainClient('localhost', 8080)
    d = Dashboard(client)
    d.start()
