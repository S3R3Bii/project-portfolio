# Run via analyze.py on a private temporary extract. No patient identifiers.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2)
d <- read.csv(args[1])
r <- read.csv(args[2])
stopifnot(nrow(d) == r$n[1], sum(d$y) == r$positives[1])
stopifnot(all(d$y %in% c(0, 1)), all(d$prob >= 0 & d$prob <= 1))
# Check concordance from midranks, independent of scikit-learn.
npos <- sum(d$y)
auc <- (sum(rank(d$prob)[d$y == 1]) - npos*(npos+1)/2) / (npos*(nrow(d)-npos))
stopifnot(abs(auc-r$auc[1]) < 1e-8, abs(mean((d$y-d$prob)^2)-r$brier[1]) < 1e-8)
for (i in seq_len(nrow(r))) {
  k <- floor(nrow(d)*r$percent[i]/100)
  count <- function(score) sum(d$y[head(order(-score, d$tie), k)])
  stopifnot(k == r$k[i], count(d$prior) == r$prior[i],
            count(d$prob) == r$model[i], count(d$util) == r$util[i])
}
cat("Verified test counts, 12 ranked queues, ROC AUC and Brier score using base R.\n")
