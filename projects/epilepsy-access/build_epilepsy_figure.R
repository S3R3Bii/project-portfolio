library(ggplot2)

args <- commandArgs(trailingOnly = TRUE)
figure_dir <- if (length(args)) args[[1]] else "."
estimates <- read.csv(file.path(figure_dir, "epilepsy_odds_ratios.csv"))
stopifnot(nrow(estimates) == 2, all(estimates$ci_low < estimates$odds_ratio),
          all(estimates$ci_high > estimates$odds_ratio))
estimates$row <- c(2, 1)
estimates$label <- c("Black patients", "Most deprived areas")
estimates$value <- sprintf("%.2f (%.2f to %.2f)", estimates$odds_ratio,
                           estimates$ci_low, estimates$ci_high)

# Redraw published aggregate estimates; do not refit a patient-level model or
# infer reference groups that the abstract does not specify.
p <- ggplot(estimates, aes(x = odds_ratio, y = row)) +
  geom_vline(xintercept = 1, color = "#9aadb9", linetype = "dashed", linewidth = 0.6) +
  geom_segment(aes(x = ci_low, xend = ci_high, yend = row),
               color = "#006b73", linewidth = 1.2) +
  geom_segment(aes(x = ci_low, xend = ci_low, y = row - .065, yend = row + .065),
               color = "#006b73", linewidth = .7) +
  geom_segment(aes(x = ci_high, xend = ci_high, y = row - .065, yend = row + .065),
               color = "#006b73", linewidth = .7) +
  geom_point(color = "#152e43", fill = "#006b73", shape = 21, size = 4.6, stroke = .7) +
  geom_text(aes(x = .19, y = row + .26, label = label), hjust = 0,
            family = "Arial", size = 6.5, color = "#152e43", fontface = "bold") +
  geom_text(aes(x = .19, y = row - .26, label = value), hjust = 0,
            family = "Arial", size = 5.7, color = "#526777") +
  scale_x_log10(breaks = c(.25, .5, 1, 2, 4), labels = c("0.25", "0.5", "1", "2", "4")) +
  scale_y_continuous(breaks = NULL) +
  coord_cartesian(xlim = c(.18, 6), ylim = c(.48, 2.57), clip = "off") +
  labs(title = "Epilepsy surgery access", subtitle = "Published adjusted estimates | 95% CI",
       x = "Adjusted odds ratio (log scale)", y = NULL) +
  theme_minimal(base_size = 19, base_family = "Arial") +
  theme(plot.background = element_rect(fill = "white", color = NA),
        panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
        panel.grid.major.x = element_line(color = "#edf3f5", linewidth = .4),
        text = element_text(color = "#152e43"),
        plot.title = element_text(size = 23, face = "bold", margin = margin(b = 8)),
        plot.subtitle = element_text(size = 17, color = "#526777", margin = margin(b = 20)),
        axis.text.x = element_text(size = 18, color = "#526777"),
        axis.title.x = element_text(size = 18, margin = margin(t = 16)),
        plot.margin = margin(20, 23, 18, 20))

for (item in list(c("epilepsy-forest-full.png", 300), c("epilepsy-forest.png", 120))) {
  ggsave(file.path(figure_dir, item[[1]]), plot = p, width = 8, height = 6,
         units = "in", dpi = as.numeric(item[[2]]), bg = "white", type = "cairo")
}
writeLines(c(paste("R:", R.version.string),
             paste("ggplot2:", as.character(packageVersion("ggplot2"))),
             "Source: https://pubmed.ncbi.nlm.nih.gov/41569707/",
             "Selected abstract estimates; see the paper for model reference groups.",
             "Recreated visualization from published aggregate values; no patient records used."),
           file.path(figure_dir, "epilepsy-figure-provenance.txt"))
