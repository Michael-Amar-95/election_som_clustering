
import copy
import csv
from math import cos
from math import sin
from random import shuffle

from numpy.random import rand


from matplotlib import pyplot as plt
import numpy as np


import pygame

# list of Hex objects
hexes = []

# list of City objects
cities = []

# pygame window
window = -1
WINDOW_BACKGROUND_COLOR = (255, 255, 255)
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
ITERATION_COUNTER_X = 150
ITERATION_COUNTER_Y = 150
WINDOW_TITLE = "election's SOM"

HEXAGON_RADIUS = 20
HEX_INITIAL_COLOR = (155, 147, 144)
MAP_STARTING_LOCATION = (200, 200)

pygame.init()
pygame.font.init()

FONT_TYPE = None
ITERATION_COUNTING_FONT_SIZE = 32
CITIES_LIST_FONT_SIZE = 16
ITERATION_COUNTING_FONT = pygame.font.Font(FONT_TYPE, ITERATION_COUNTING_FONT_SIZE)
CITIES_LIST_FONT = pygame.font.Font(FONT_TYPE, CITIES_LIST_FONT_SIZE)



# learning rate (relevant to update_neighbors function)
LEARNING_RATE = 1

# number of possible solutions
NUM_OF_SOLUTIONS = 10

# number of iterations for every solution
NUM_OF_ITERATIONS = 50


'''
Hexagon object.
contain the fields:
coordinates - the location of the hexagon in the window
color - the color of the hexagon (relevant to the draw function)
values - vector of 13 random values in range 0-1
neighbors - dictionary such that (k,v) is:
    k - the distance from the hexagon
    v - all the other hexagons in the map that the distance
        from them to the this hexagon is k
'''
class Hexagon:
    def __init__(self, coordinates, color, values):
        self.coordinates = coordinates
        self.color = color
        self.values = values
        self.neighbors = []
        x = coordinates[4][0]
        y = coordinates[4][1]
        width = 30
        height = 30
        self.rect = pygame.Rect(x, y, width, height)
        self.hoverd = False
        self.cities_names = set()


    def __str__(self):
        text = "coordinates: %s\n" \
               "color: %s\n"\
               "values: %s\n" % \
               (self.coordinates, self.color, self.values)
        return text

    def draw(self, window):
        if self.hoverd:
            self.draw_cities_names()
        pygame.draw.polygon(window, self.color, self.coordinates)

    def draw_cities_names(self):

        for i, name in enumerate(self.cities_names):
            text = f"{name}"
            text_surface = CITIES_LIST_FONT.render(text, True, (0, 0, 0))
            window.blit(text_surface, (5, 5+12*i))


'''
City object.
contain the fields:
name - city name
social_economic_class - social economic class of the city
values - vector of 13 values that represent votes for every
         political party in last election in this specific city.
         we normalize the values to be in range 0-1
'''
class City:
    def __init__(self, name, social_economic_class, values):
        self.name = name
        self.social_economic_class = social_economic_class
        self.values = values

    def __str__(self):
        text = "name: %s\n" \
               "social_economic_class: %s\n"\
               "values: %s\n" % \
               (self.name, self.social_economic_class, self.values)
        return text



# calculate hexagon coordinates according to the
# radius of the hexagon's Circumscribed circle
# and the position in the window
def hex_coordinates(radius, position):
    pi2 = 2 * 3.14
    points = []
    for i in range(0, 6):
        points.append((cos(i / 6 * pi2) * radius + position[0],
                       sin(i / 6 * pi2) * radius + position[1]))

    return points

# giving raduis of hexagon's Circumscribed circle,
# starting position in the window, and number of hexagons
# create column of hexagons in the map
def initialize_col(radius, location, size_of_col):
    for i in range(size_of_col):
        new_location = (location[0], location[1] + 36 * i)
        points = hex_coordinates(radius, new_location)
        values = rand(13)#randint(0, 1000, 14)
        hexes.append(Hexagon(points, HEX_INITIAL_COLOR, values))

# create hexagon grid that contain 61 hexagons.
# map has 9 columns, number of hexagons in every column (from left to right):
# 5 6 7 8 9 8 7 6 5
# 5+5 + 6+6 + 7+7 + 8+8 + 9 = 61
def initialize_hex_grid(radius, location):
    for i in range(4):
        initialize_col(radius, location, 5 + i)
        location = (location[0] + 30, location[1] - 19)


    initialize_col(radius, location, 9)
    location = (location[0] + 30, location[1] + 19)

    for i in range(1, 5):
        initialize_col(radius, location, 9 - i)
        location = (location[0] + 30, location[1] + 19)

# draw the grid
def draw_grid():
    for h in hexes:
        h.draw(window)

# normalize given data to range 0-1
def normalize_data(data):
    return (data - np.min(data)) / (np.max(data) - np.min(data))

# initialize pygame window
def initialize_map():
    pygame.init()
    global window
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)

    window.fill(WINDOW_BACKGROUND_COLOR)
    initialize_hex_grid(HEXAGON_RADIUS, MAP_STARTING_LOCATION)


# read csv file and initial cities
def read_csv(path):
    file = open(path)
    csvreader = csv.reader(file)
    csvreader = list(csvreader)
    csvreader = csvreader[1:]
    rows = []
    cities_names = []
    cities_social_economoic_status = []
    values = []

    for row in csvreader:
        val = []
        for i in range(3, len(row)):
            val.append(int(row[i]))

        cities_names.append(row[0])
        cities_social_economoic_status.append(row[1])
        values.append(np.array(val))
        rows.append(row)

    file.close()
    return cities_names, cities_social_economoic_status, values

# initial cities list according to csv data
def initial_cities(names, economic_states, values):
    for i in range(len(names)):
        cities.append(City(names[i], economic_states[i], values[i]))

# find hexagons neighbors for every hexagon in the map
# using euclidian distance.
def find_neighboors(hex1):
    neighboors = {}
    for h in hexes:
        dist = np.linalg.norm(np.asarray(hex1.coordinates) - np.asarray(h.coordinates))
        dist = round(dist)
        if dist in neighboors:
            neighboors[dist].append(h)
        else:
            neighboors[dist] = [h]

    return neighboors

# find the closest hex to a given city.
# closest in terms of minimum RMSE (hex.values, city.values)
def find_closest_hex(city):
    min_dist = float('inf')
    closest_hex = hexes[0]
    for h in hexes:
        # calculate RMSE
        dist = RMSE(h.values, city.values)
        if dist < min_dist:
            min_dist = dist
            closest_hex = h

    return closest_hex, min_dist

# update hexagon values accodring to the
# the formula:
# N(t+1) = N(t) - LR * scale * distance
# such that:
# LR - stands for Learning rate.
#      decrease after every iteration
#      in order to not ruin what we already achived
#
# scale - in order to change neighbors values too
#         but with smaller change.
#         scale = 0.5 ^ i
#         such that i represent the neighbors location.
#         closest hexagon = 0.5 ^ 0 = 1
#         1st neighbors =  0.5 ^ 1 = 0.5
#         2st neighbors =  0.5 ^ 2 = 0.25
#         and so on
def update_hex_values(h, scale, dist):
    update = dist * scale
    h.values = h.values + LEARNING_RATE * update / 100

# update hexagon's neighbors values
def update_neighboors(hex1, dist):
    i = 0
    for k, v in hex1.neighbors.items():
        scale = 0.5 ** i
        for h in v:
            update_hex_values(h, scale, dist)
        i += 1
        # update only the 6 closest neighbors circles
        # after that the change is infinitesimal
        if i == 6:
            break


# find the k closest cities for specific hexagon
def find_k_closest_cities(h, k):
    closest_cities = []
    cities_copy = copy.deepcopy(cities)
    for i in range(k):
        min_dist = float('inf')
        closest_city = -1
        for c in cities_copy:
            dist = np.sqrt(np.mean((h.values - c.values) ** 2))
            if dist < min_dist:
                min_dist = dist
                closest_city = c

        cities_copy.remove(closest_city)
        closest_cities.append(closest_city)

    return closest_cities


# find the closest city to specific hexagon
def find_closest_city(h):
    min_dist = float('inf')
    closest_city = -1
    for c in cities:
        dist = np.sqrt(np.mean((h.values - c.values) ** 2))
        if dist < min_dist:
            min_dist = dist
            closest_city = c

    return closest_city, min_dist

def map_cities_to_hexgon():

    cities_to_hex = {}

    # map the closest cities for each cell on the grid (at most 10 cities)
    for c in cities:
        sort_hexes(c)
        for h in hexes:
            if h in cities_to_hex:
                if len(cities_to_hex[h]) < 8:
                    cities_to_hex[h].append(c)
                    break
                else:
                    continue
            else:
                cities_to_hex[h] = [c]
                break

    return cities_to_hex

def initial_cities_names(cities_to_hex):

    for h in hexes:
        h.cities_names.clear()

    for k, v in cities_to_hex.items():

        hexagon = k
        hexagon_cities = v

        for c in hexagon_cities:
            hexagon.cities_names.add(c.name)


def get_avg_e_class(cities):
    avg = 0
    for c in cities:
        avg += int(c.social_economic_class)

    avg /= len(cities)
    return avg


def update_grid_cells_color(cities_to_hex):

    # calculate cell's color as a function of the average of the
    # cities economic classes that mapped to him.
    for k, v in cities_to_hex.items():
        h = k
        hex_cities = v
        avg_e_class = get_avg_e_class(hex_cities)

        color_scale = round(avg_e_class)

        update_cell_color(h, color_scale)


def update_cell_color(h, color_scale):

    if color_scale >= 5:
        h.color = (color_scale * 15 + 100, 0, 0)
    else:
        h.color = (color_scale * 15 + 50, 0, 0)

# map cities to cells.
# assign color for every hexagon in the grid
# according to the average of the economical class
# of the cities that mapped to the cell
def paint_map():

    cities_to_hex = map_cities_to_hexgon()
    initial_cities_names(cities_to_hex)
    update_grid_cells_color(cities_to_hex)
    return cities_to_hex

# evaluate solution according to
# how much every city is far from her closest
# hexagon
def numerical_evaluation():
    error = 0

    # calculate the distance of every city
    # from her closest hexagon.
    # sum all the distnces and return the avg error
    for c in cities:
        h, dist = find_closest_hex(c)
        error += dist

    return error/len(cities)


# evaluate solution according to
# how much two city's closest hexagon are far
# from each other.
def topological_evaluation():
    error = 0

    for c in cities:
        sort_hexes(c)
        h1 = hexes[0]
        h2 = hexes[1]
        dist = np.linalg.norm(np.array(h1.coordinates) - np.array(h2.coordinates))
        error += dist

    return error/len(cities)

# print all cities (names) and their closest hexagon (coordinates)
def print_city_and_matching_hex(city_to_hex):
    for k, v in city_to_hex.items():
        hex = k
        coordinates = hex.coordinates
        rounded_coordinates = []
        for c in coordinates:
            c0 = round(c[0], 2)
            c1 = round(c[1], 2)
            rounded_coordinates.append((c0, c1))

        cities_list = v
        for c in cities_list:
            print(c.name)
            print(rounded_coordinates)
            print("\n")

# evaluate solution according to topological error and
# numerical error
def evalute_solution():
    return 0.3 * numerical_evaluation() + 0.7 * topological_evaluation()


# plot score of every solution
def plot(y):
    x = range(NUM_OF_SOLUTIONS)

    plt.plot(x, y)

    # Naming the x-axis, y-axis and the whole graph
    plt.xlabel("Solution")
    plt.ylabel("AVG Error")

    # To load the display window
    plt.show()

# initialize cities obejcts and grid objects (hexagons)
def initialize_objects(path):
    cities_names, cities_social_economoic_status, values = read_csv(path)
    values = normalize_data(values)

    initial_cities(cities_names, cities_social_economoic_status, values)

    # initiate pygame and give permission
    # to use pygame's functionality.
    initialize_map()

    initial_hexes_neigbors()

# find topological neighbors of all the map's hexagons
# according to the metrica above
def initial_hexes_neigbors():
    for h in hexes:
        neighbors = find_neighboors(h)
        h.neighbors = dict(sorted(neighbors.items()))


# draw iteration counter
def draw_iteration_counting(font, i):
    # create a text surface object,
    # on which text is drawn on it.
    text = font.render(f"{i}", True, (0, 255, 0), (0, 0, 128))

    # create a rectangular object for the
    # text surface object
    textRect = text.get_rect()

    # set the center of the rectangular object.
    textRect.center = (ITERATION_COUNTER_X // 2, ITERATION_COUNTER_Y // 2)

    window.blit(text, textRect)

# update neighbors of all map's hexagons
# according to the metrica explained above
def update_cities_neighboors():
    for c in cities:
        h, dist = find_closest_hex(c)
        update_neighboors(h, dist)

# assign every hexagon's color to gray
def initial_grid_color():
    for h in hexes:
        h.color = HEX_INITIAL_COLOR

# SOM network
def SOM():
    global LEARNING_RATE

    for i in range(NUM_OF_ITERATIONS):
        #removed_hex.clear()

        # LR decreases every iteration
        LEARNING_RATE -= 0.001
        initial_grid_color()

        check_for_quit_event()

        update_cities_neighboors()

        city_to_hex = paint_map()

        # draw elements
        draw_iteration_counting(ITERATION_COUNTING_FONT, i)

        draw_grid()
        pygame.display.update()

    return city_to_hex

# check if the user close the window
# and if yes quit normally
def check_for_quit_event():
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        pygame.display.update()


def with_plot(avg_error, best_solution_city_to_hex):
    # plot solutions score
    plot(avg_error)

    print_city_and_matching_hex(best_solution_city_to_hex)

    while 1:
        check_for_quit_event()


# calculate distance using RMSE
def RMSE(v1, v2):
    return np.sqrt(np.mean((v1 - v2) ** 2))


# sort hexes according to the distance from specific city
def sort_hexes(city):

    hexes.sort(key=lambda h: RMSE(h.values, city.values))


# interactive graph - when the user place his mouse
# over cell, list of the cities mapped to this cell
# shown on the screen
def with_cities_names():

    while 1:
        check_for_quit_event()
        window.fill(WINDOW_BACKGROUND_COLOR)
        pos = pygame.mouse.get_pos()
        for h in hexes:
            h.hoverd = h.rect.collidepoint(pos)

        draw_grid()
        pygame.display.update()

# find solutions to the problem
# in order to get new solutions we
# shuffle the cities list in every iteration
def find_solutions():
    global hexes, LEARNING_RATE
    avg_error = []
    min_error = float('inf')
    best_solution_city_to_hex = []

    # save the original hexes in order to
    # evaluate other solutions
    original_hexes = copy.deepcopy(hexes)
    best_solution = -1

    for j in range(NUM_OF_SOLUTIONS):
        shuffle(cities)
        LEARNING_RATE = 1
        city_to_hex = SOM()

        error = evalute_solution()

        if error < min_error:
            min_error = error
            best_solution = copy.deepcopy(hexes)

            best_solution_city_to_hex = city_to_hex

        avg_error.append(error)

        hexes = copy.deepcopy(original_hexes)

        # clear pygame screen
        window.fill(WINDOW_BACKGROUND_COLOR)
        pygame.display.update()

    hexes = copy.deepcopy(best_solution)

    return best_solution_city_to_hex, avg_error

def plot_shuffled_csv_impact(y):
    x = range(10)

    plt.plot(x, y)

    # Naming the x-axis, y-axis and the whole graph
    plt.xlabel("Seed")
    plt.ylabel("AVG Error")

    # To load the display window
    plt.show()

def main(path, opt):
    global hexes, window

    initialize_objects(path)

    #y = []
    #shuffle_number = 2
    #seed(shuffle_number)
    #shuffle_number += 1
    #print(cities[0])

    best_solution_city_to_hex, avg_error = find_solutions()
    #y.append(min(avg_error))

    initial_grid_color()
    paint_map()
    draw_grid()
    pygame.display.update()

    if opt == '1':
        with_plot(avg_error, best_solution_city_to_hex)

    if opt == '2':
        with_cities_names()


if __name__ == '__main__':
    path = input('Please Enter Path For Input File.\n')
    opt = input('In Order To See Graph Of Solutions Scores Press 1.\n'
              'In Order To See Which Cities Mapped To Which Hexagon Press 2.\n')
    main(path, opt)
