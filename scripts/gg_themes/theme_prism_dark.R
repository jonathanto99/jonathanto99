#!/usr/bin/env Rscript

library(ggplot2)
library(ggprism)

# Define the dark theme function
theme_prism_dark <- function(base_size = 14) {

  theme_prism(base_size = base_size, border = TRUE) +

    theme(
      # Background
      plot.background = element_rect(fill = "#121212", color = NA),
      panel.background = element_rect(fill = "#121212", color = NA),

      # Gridlines
      panel.grid.major = element_line(color = "#383838"),
      panel.grid.minor = element_line(color = "#252525"),

      # Text
      text = element_text(color = "#E0E0E0"),
      plot.title = element_text(color = "white", face = "bold", size = base_size + 2),
      plot.subtitle = element_text(color = "#CCCCCC"),
      axis.title = element_text(color = "#CCCCCC"),
      axis.text = element_text(color = "#BDBDBD"),

      # Axes and ticks
      axis.line = element_line(color = "#888888"),
      axis.ticks = element_line(color = "#888888"),

      # Legend
      legend.background = element_rect(fill = "#121212", color = NA),
      legend.key = element_rect(fill = "#121212", color = NA),
      legend.text = element_text(color = "#E0E0E0"),
      legend.title = element_text(color = "white")
    )
}

if (sys.nframe() == 0) {
  print("This script defines the theme_prism_dark function. To use it, source this file and call theme_prism_dark() in your ggplot2 code.")
  theme_prism_dark()
}
