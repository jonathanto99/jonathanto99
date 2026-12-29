#!/usr/bin/env Rscript

library(ggplot2)
library(ggprism)

source("theme_prism_dark.r")

# Example plot using mtcars
theme_set(theme_prism_dark())

p <- ggplot(mtcars, aes(wt, mpg, color = factor(cyl))) +
  geom_point(size = 3) +
  scale_color_prism(palette = "flames") +
  labs(
    title = "Fuel Economy vs. Weight",
    x = "Weight (1000 lbs)",
    y = "Miles per Gallon",
    color = "Cylinders"
  ) +
  theme()

print(p)
