# Independent checks in base R. No Python code, fitted model or workbook is loaded.
read_table <- function(path) read.csv(path, stringsAsFactors = FALSE,
                                      na.strings = c("", "NA", "NaN"))
agree <- function(a, b, tolerance = 1e-5) {
    stopifnot(length(a) > 0, length(a) == length(b),
              all(is.finite(a)), all(is.finite(b)))
    err <- max(abs(a - b))
    if (err > tolerance) stop(sprintf("Largest difference %.9f exceeds %.9f", err, tolerance))
    err
}
# Re-express prices as USD per short ton, cents per lb and dollars per bushel.
spread <- function(x) {
    lb_per_tonne <- 1000 / 0.45359237
    meal <- x$meal * 2000 / lb_per_tonne
    oil <- x$oil * 100 / lb_per_tonne
    beans <- x$beans / (lb_per_tonne / 60)
    meal * 0.022 + oil * 0.11 - beans
}
prices <- read_table("data/prices.csv")
history <- read_table("results/finance_historical.csv")
components <- read_table("results/components.csv")
future <- read_table("results/finance_forecast.csv")
close <- read_table("results/finance_close.csv")
bridge <- read_table("results/finance_bridge.csv")
pred <- read_table("results/forecasts.csv")
metric <- read_table("results/metrics.csv")

stopifnot(!anyDuplicated(prices$month), identical(prices$month, history$month))
s <- spread(prices)
gap <- agree(s, prices$spread)
agree(s, history$spread)
# First 600k bushels at ordinary cost, remaining 200k at premium.
cost <- 3 * .08 + .2 * .65 + .35 + .26 + .21 + 12 * .06 * 30 / 360
profit <- function(m) 600000 * (m - cost) + 200000 * (m - cost - .15) - 150000
agree(profit(s), history$operating_profit, .02)
stopifnot(nrow(future) == 3)
for (m in future$month) {
    path <- components[components$origin == max(components$origin) & components$target == m, ]
    stopifnot(nrow(path) == 1)
    agree(profit(spread(path)), future$operating_profit[future$month == m], .02)
}
budget <- close[close$kind == "budget", ]
actual <- close[close$kind == "actual", ]
q <- tail(prices, 1)
stopifnot(nrow(budget) == 1, nrow(actual) == 1, actual$month == q$month)
last_budget <- components[components$h == 3 & components$target == q$month, ]
fit <- spread(last_budget)
earned <- 750000 * (spread(q) - cost - .05) - 150000 * .15 - 160000
agree(profit(fit), budget$operating_profit, .02)
agree(earned, actual$operating_profit, .02)
agree(sum(bridge$usd[1:7]), earned, .02)
agree(bridge$usd[8], earned, .02)
cat(sprintf("Unit and P&L checks passed for %d months. Max spread error %.9g USD/bu.\n", nrow(prices), gap))

# Reprice all optional capacity decisions against two feasible production levels.
test <- pred[is.finite(pred$actual), ]
stopifnot(!anyDuplicated(test[c("origin", "h", "model")]))
truth <- s[match(test$target, prices$month)]
agree(test$actual, truth)
stopifnot(all(test$action %in% c(600000, 800000)))
earn_low <- 600000 * (truth - cost)
earn_high <- profit(truth) + 150000
earned <- ifelse(test$action == 800000, earn_high, earn_low)
regret <- pmax(earn_low, earn_high) - earned
agree(earned, test$contribution, .02)
agree(regret, test$regret, .02)
for (i in seq_len(nrow(metric))) {
    x <- metric[i, ]
    k <- test$h == x$h & test$model == x$model
    stopifnot(sum(k) == x$n)
    mae <- mean(abs(test$pred[k] - truth[k]))
    agree(mae, x$mae)
    agree(mean(regret[k]), x$regret, .02)
    if (x$model %in% c("naive", "ml", "override")) {
        cat(sprintf("%s h=%d  n=%d  MAE=%.6f USD/bu  regret=%.2f USD/month\n",
                    x$model, x$h, sum(k), mae, mean(regret[k])))
    }
}
cat(sprintf("Verified %d forecast decisions and %d model-horizon scores.\n", nrow(test), nrow(metric)))
