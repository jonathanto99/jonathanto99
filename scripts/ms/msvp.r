#!/usr/bin/env Rscript

## Volcano Plot Exercise
library(ggplot2)
library(dplyr)
library(ggprism)

p_cutoff <- 0.05
lfc_cutoff <- 1

# Create a data frame with protein IDs, log2 fold changes, and p-values
proteomics_data <- data.frame( 
  Protein_ID = c("Albumin", "Keratin", "Tubulin", "Actin", "Myosin", "Casein", "Insulin", "Hsp70", "GAPDH", "P53"),
  log2FC = c(0.1, 4.5, -0.2, -3.8, 0.05, 5.2, -4.1, 1.2, -0.1, 2.5),
  p_val = c(0.85, 0.001, 0.65, 0.0005, 0.92, 0.0001, 0.002, 0.04, 0.78, 0.03)
)

# Create a grouping column for coloring
processed_data <- proteomics_data |> 
  mutate( 
    neg_log10_p = -log10(p_val), 
    Category = case_when(
      p_val < p_cutoff & log2FC > lfc_cutoff ~ "Up", 
      p_val < p_cutoff & log2FC < -lfc_cutoff ~ "Down",
      TRUE ~ "NS"
    ) 
  )

# Create the volcano plot
volcano_plot <- ggplot(processed_data, aes(x = log2FC, y = neg_log10_p, color = Category)) +
  geom_vline(xintercept = c(-lfc_cutoff, lfc_cutoff), linetype = "dashed", color = "grey50") + 
  geom_hline(yintercept = -log10(p_cutoff), linetype = "dashed", color = "grey50") + 
  geom_point(size = 2.5, alpha = 0.8) + 
  geom_text(aes(label = ifelse(Category != "NS", Protein_ID, "")), check_overlap = TRUE, nudge_y = 0.5, size = 2) +
  scale_color_discrete(breaks = c("Up", "Down", "NS")) +
  labs(
    title = "Differential Expression: Drug vs Control",
    x = expression(log[2]~"fold-change"),
    y = expression(-log[10]~"p-value"),
  ) +
  theme_prism(base_size = 10)

print(volcano_plot) 
