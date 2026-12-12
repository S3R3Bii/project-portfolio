# Run from this directory. Only public data bundled with survival are used.
library(survival)
library(lme4)
library(ggplot2)
data(pbc, package = "survival")
if (!exists("pbcseq")) data(pbcseq, package = "survival")
visits <- pbcseq[order(pbcseq$id, pbcseq$day), ]
stopifnot(!anyDuplicated(visits[c("id","day")]), all(visits$day <= visits$futime),
          all(visits$bili > 0), !anyNA(visits[c("id","bili","day","trt")]))
visits$years <- visits$day / 365.25
visits$arm <- factor(visits$trt)
base <- subset(visits, day == 0)
stopifnot(!anyDuplicated(base$id), setequal(base$id, visits$id),
          all(base$status %in% 0:2), all(base$futime > 0))
# Repeated visits answer a different question from baseline survival.
long <- lmer(log2(bili) ~ years * arm + (1 + years | id), data = visits)
stopifnot(!isSingular(long), is.null(long@optinfo$conv$lme4$messages), long@optinfo$conv$opt == 0)
cox <- coxph(Surv(futime, status == 2) ~ log2(bili) + age + arm, data = base, x = TRUE)
print(summary(long))
print(summary(cox))
ph <- cox.zph(cox)
stopifnot(nobs(long) == nrow(visits), cox$n == nrow(base),
          cox$nevent == sum(base$status == 2), all(is.finite(coef(cox))),
          all(is.finite(ph$table)))
write.csv(ph$table, "diagnostics.csv")
print(ph)
write.csv(as.data.frame(coef(summary(long))), "mixed-effects.csv")
write.csv(as.data.frame(summary(cox)$conf.int), "hazard-ratios.csv")
counts <- as.data.frame(table(visits$id))
totals <- data.frame(group = c("Baseline only","Repeat measurements"),
                     people = c(sum(counts$Freq == 1),sum(counts$Freq > 1)))
stopifnot(sum(totals$people) == nrow(base))
chart <- ggplot(totals, aes(group,people)) +
  geom_col(fill = "#007c78",width = .54) +
  geom_text(aes(label = people),vjust = -.45, size = 6) +
  scale_y_continuous(expand = expansion(mult = c(0,.17))) +
  labs(title = "Who contributes repeated measurements?", x = NULL, y = "Participants") +
  theme_minimal(base_size = 16)
ggsave("visit-coverage.png", chart, width = 8, height = 4, dpi = 160)
writeLines(gsub("/[^ ]+/", "", capture.output(sessionInfo())), "session.txt")
