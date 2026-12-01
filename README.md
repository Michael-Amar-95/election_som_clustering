# Election Data Clustering with Self-Organizing Maps

## Overview

This project implements a Self-Organizing Map (SOM) to explore and visualize voting patterns across approximately 200 Israeli cities in the 24th Knesset elections (2021).

A hexagonal SOM grid containing 61 neurons is used to map cities according to their voting distributions. The resulting map provides a two-dimensional representation of similarities between cities, allowing cities with similar voting patterns to be mapped to nearby regions.

The implementation also incorporates socioeconomic data to visualize the socioeconomic characteristics of the mapped cities.

## Methodology

### Self-Organizing Map (SOM)

A Self-Organizing Map is an unsupervised neural network used for dimensionality reduction and clustering visualization.

Each neuron in the SOM contains a weight vector with the same dimensionality as the input data. During training, each input sample is matched to its closest neuron, and the neuron's weights and those of its neighboring neurons are updated.

This competitive learning process gradually organizes the neurons so that similar input samples are represented by nearby locations on the map.

### Input Representation

Each city is represented by a 13-dimensional vector describing its voting distribution across political parties.

The input vectors are normalized to the range [0, 1] before training.

Each SOM neuron is initialized with a random 13-dimensional weight vector.

### Hexagonal Grid

The SOM uses a hexagonal topology consisting of 61 neurons arranged in nine columns:

5, 6, 7, 8, 9, 8, 7, 6, 5

The hexagonal structure provides a two-dimensional representation while preserving neighborhood relationships between neurons.

### Best Matching Unit (BMU)

For each city, the Best Matching Unit (BMU) is identified by finding the neuron whose weight vector has the smallest Root Mean Square Error (RMSE) relative to the city's voting vector.

The RMSE is calculated as:

RMSE(x, w) = sqrt(mean((x - w)^2))

where:
- x is the city's voting vector.
- w is the neuron's weight vector.

### Neighborhood Updates

After identifying the BMU, the neuron and its neighboring neurons are updated.

The update strength decreases with the neuron's distance from the BMU:

- BMU: 1.0
- First neighborhood: 0.5
- Second neighborhood: 0.25
- Subsequent neighborhoods: progressively smaller updates.

The learning rate is gradually reduced during training.

## Training Process

The training process consists of multiple iterations over the input cities.

To examine the effect of input ordering and initialization, the SOM is trained using 10 different solutions.

The order of cities is shuffled between runs, and the learning rate is reset for each solution.

Each solution is trained for 50 iterations.

The solution with the lowest evaluation score is selected as the final map.

## Solution Evaluation

Two complementary metrics are used to evaluate the resulting SOM.

### Numerical Evaluation

Measures the average RMSE between each city and its closest neuron.

This metric evaluates how well the neurons represent the input voting patterns.

### Topological Evaluation

For each city, the two closest neurons are identified according to their weight vectors.

The Euclidean distance between their positions on the map is calculated and averaged across all cities.

This metric evaluates the spatial organization of the mapped cities.

### Combined Evaluation

The final evaluation score combines both metrics:

Score = 0.3 * Numerical Error + 0.7 * Topological Error

A lower score indicates a better solution according to the implemented evaluation function.

## Socioeconomic Visualization

In addition to voting patterns, the map visualizes the socioeconomic characteristics of the cities.

Each neuron is colored according to the average socioeconomic classification of the cities mapped to it.

This allows visual exploration of potential relationships between voting patterns and socioeconomic characteristics.

The socioeconomic classification is used for visualization and is not part of the SOM input vectors.

## Interactive Visualization

The project uses Pygame to display the hexagonal SOM.

The visualization supports:

- Displaying the 61-neuron hexagonal grid.
- Coloring neurons according to the average socioeconomic classification of their mapped cities.
- Displaying the names of cities mapped to each neuron when hovering over it.
- Visualizing the training iteration counter.

Matplotlib is used to plot the evaluation scores of the different SOM solutions.

## Technologies and Methods

- Python
- NumPy
- Pygame
- Matplotlib
- Self-Organizing Maps (SOM)
- Unsupervised Learning
- Clustering
- Dimensionality Reduction
- RMSE-based similarity measurement
- Hexagonal grid topology
- Data visualization

## Project Structure

election_som_clustering/
|
|-- election_som.py
|-- README.md

## Input Data

The program expects an external CSV file containing city-level election results and socioeconomic classifications.

The input data includes:
- City names
- Socioeconomic classifications
- Voting values for 13 political parties

The dataset is not included in this repository.

## Running the Project

Install the required Python packages:

pip install numpy pygame matplotlib

Run the program:

python election_som.py

When prompted, provide the path to the input CSV file.

The program then trains multiple SOM solutions and displays the selected map.

## Conclusion

This project explores the use of Self-Organizing Maps for unsupervised analysis of election data.

By mapping cities according to their voting patterns onto a hexagonal two-dimensional grid, the implementation provides an intuitive way to investigate similarities between cities and explore their relationship with socioeconomic characteristics.
