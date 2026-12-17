# Lab: approximate a posterior on a grid and compare it with the exact Beta posterior.
# Data: 7 successes in 20 trials. Prior: Beta(1, 1), the uniform prior on the proportion.
# Run it from any folder with:
#   Rscript grid-posterior.R

successes <- 7
trials <- 20

# The exact posterior is Beta(successes + 1, trials - successes + 1).
a <- successes + 1
b <- trials - successes + 1
exact_mean <- a / (a + b)
exact_tail <- pbeta(0.5, a, b, lower.tail = FALSE)
cat(sprintf("exact: posterior mean %.4f, P(theta > 0.5) %.4f\n", exact_mean, exact_tail))

# The grid posterior: prior times likelihood at each grid value, rescaled to sum to one.
for (grid_size in c(11, 101, 1001)) {
  theta <- seq(0, 1, length.out = grid_size)
  prior <- rep(1, grid_size)
  likelihood <- dbinom(successes, trials, theta)
  posterior <- prior * likelihood / sum(prior * likelihood)
  grid_mean <- sum(theta * posterior)
  grid_tail <- sum(posterior[theta > 0.5])
  cat(sprintf("grid of %4d values: posterior mean %.4f, P(theta > 0.5) %.4f, tail error %+.4f\n",
              grid_size, grid_mean, grid_tail, grid_tail - exact_tail))
}
