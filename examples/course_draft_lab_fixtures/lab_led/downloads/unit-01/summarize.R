# Lab 1 starter script: summarize reaction times by condition.
# Run it from the folder that holds reaction-times.csv:
#   Rscript summarize.R
# It reads the data, splits the times by condition, and prints one summary line per condition.

times <- read.csv("reaction-times.csv")
groups <- split(times$time_ms, times$condition)

for (name in sort(names(groups))) {
  values <- groups[[name]]
  cat(sprintf("%s: n = %d, mean = %.1f ms, sd = %.2f ms\n",
              name, length(values), mean(values), sd(values)))
}
