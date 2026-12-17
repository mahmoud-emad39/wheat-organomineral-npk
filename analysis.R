# analysis.R
#
# One-way analysis of variance and Tukey HSD for the wheat pot trial, run on the
# plot-level data rather than on the treatment means of the paper tables.
#
# What it does
#   1. Reads data/trial_tidy.csv, the trial in long form, one row per measured
#      value, with the columns: variable, stage, treatment, rep, value.
#   2. For every variable x stage combination it fits a one-way ANOVA,
#        value ~ treatment
#      and keeps the p value of the treatment term.
#   3. Runs Tukey's HSD on the same fit. The untreated control carries six
#      replicates and each fertiliser treatment three, so the pairwise standard
#      errors are the Tukey-Kramer ones, sqrt(MSE / 2 * (1/ni + 1/nj)), and the
#      p values come from the studentised range distribution with the ANOVA
#      residual degrees of freedom.
#   4. Turns those pairwise comparisons into one significance letter per
#      treatment (see tukey_letters below) and writes results/anova_table.csv
#      with the columns: variable, stage, treatment, n, mean, se, letter,
#      anova_p.
#
#   mean is the treatment mean, rounded to three decimals. se is the standard
#   error of that mean from the pooled ANOVA error mean square, sqrt(MSE / n),
#   rounded to three decimals. anova_p is the p value of the treatment term in
#   the ANOVA, written at R's default precision.
#
# Packages
#   None beyond base R. aov() and ptukey() are in stats, read.csv() and
#   write.csv() in utils, both of which ship with every R installation, so
#   there is nothing to install.
#
# How to run it, from the repository root:
#   Rscript analysis.R
#
# It also works from inside a session, on a data frame you already have. If a
# data frame called d is in the session (for example d <- read.csv(...) on your
# own copy of the file), that frame is the data and nothing is read from disk:
#   source("analysis.R")
#
# Output: results/anova_table.csv (154 rows: 22 variable x stage combinations
# x 7 treatments), and the ANOVA and the letters printed as it goes.

data_file <- "data/trial_tidy.csv"
out_file  <- "results/anova_table.csv"
alpha     <- 0.05

# Significance letters -------------------------------------------------------
#
# Treatments are sorted by mean, highest first. The highest mean opens group
# "a". Each following treatment joins the open group until one differs from the
# group's highest mean by Tukey's honestly significant difference at alpha; that
# treatment opens the next group, and the scan continues from there. Every
# treatment ends up with a single letter.
#
# Two treatments that share a letter are not separated at alpha. Two treatments
# with different letters are not necessarily separated from each other: the
# comparison is always made against the highest mean of the open group, so a
# letter says "not different from this group's top", not "different from every
# treatment in the next group".
tukey_letters <- function(means, n, mse, df, alpha = 0.05) {
  ord    <- order(-means)
  m      <- means[ord]
  ns     <- n[ord]
  labels <- names(means)[ord]
  k      <- length(m)
  out    <- character(k)
  group  <- 0L
  i      <- 1L

  while (i <= k) {
    group  <- group + 1L
    letter <- letters[group]
    out[i] <- letter
    j <- i + 1L
    while (j <= k) {
      sed <- sqrt(mse / 2 * (1 / ns[i] + 1 / ns[j]))
      q   <- abs(m[i] - m[j]) / sed
      p   <- ptukey(q, nmeans = k, df = df, lower.tail = FALSE)
      if (p < alpha) break
      out[j] <- letter
      j <- j + 1L
    }
    i <- j
  }

  stats::setNames(out, labels)
}

# The data -------------------------------------------------------------------
# A data frame called d already in the session wins; otherwise the CSV is read
# from disk. Either way the frame needs the columns below.
if (exists("d") && is.data.frame(d)) {
  dat <- d
  cat("Using the data frame d from the session (", nrow(dat), "rows ).\n", sep = " ")
} else {
  dat <- read.csv(data_file, stringsAsFactors = FALSE, strip.white = TRUE)
  cat("Read", data_file, ":", nrow(dat), "rows.\n")
}

needed <- c("variable", "stage", "treatment", "rep", "value")
missing_cols <- setdiff(needed, names(dat))
if (length(missing_cols) > 0) {
  stop("data/trial_tidy.csv is missing: ", paste(missing_cols, collapse = ", "))
}

# A few stage labels in the raw export carry stray whitespace (" seeds"), which
# would otherwise split one stage into two.
dat$variable  <- trimws(dat$variable)
dat$stage     <- trimws(dat$stage)
dat$treatment <- trimws(dat$treatment)

# One-way ANOVA and Tukey HSD per variable and stage -------------------------
keys <- unique(dat[c("variable", "stage")])
keys <- keys[order(keys$variable, keys$stage, method = "radix"), ]
row.names(keys) <- NULL

rows <- vector("list", nrow(keys))

for (i in seq_len(nrow(keys))) {
  v <- keys$variable[i]
  s <- keys$stage[i]
  sub <- dat[dat$variable == v & dat$stage == s, ]

  fit <- stats::aov(value ~ treatment, data = sub)
  tab <- summary(fit)[[1]]

  p_value <- tab[["Pr(>F)"]][1]
  mse     <- tab[["Mean Sq"]][2]
  df_err  <- fit$df.residual

  trt   <- sort(unique(sub$treatment), method = "radix")
  means <- vapply(trt, function(t) mean(sub$value[sub$treatment == t]), numeric(1))
  ns    <- vapply(trt, function(t) sum(sub$treatment == t), numeric(1))
  names(means) <- trt
  names(ns)    <- trt

  let <- tukey_letters(means, ns, mse, df_err, alpha)

  rows[[i]] <- data.frame(
    variable  = v,
    stage     = s,
    treatment = trt,
    n         = as.integer(ns),
    mean      = round(means, 3),
    se        = round(sqrt(mse / ns), 3),
    letter    = unname(let[trt]),
    anova_p   = p_value,
    stringsAsFactors = FALSE
  )

  cat(sprintf(
    "\n%-11s %-15s F(%d, %2d) = %6.2f  p = %8.5f  %s\n",
    v, s, tab[["Df"]][1], df_err, tab[["F value"]][1], p_value,
    if (p_value < alpha) "treatment effect significant" else "not significant"
  ))
  # the treatments in mean order, highest first, each with its letter
  ord <- order(-means)
  cat("   ",
      paste(sprintf("%s %.3f %s", trt[ord], means[ord], let[trt[ord]]), collapse = " | "),
      "\n")
}

res <- do.call(rbind, rows)
res <- res[order(res$variable, res$stage, res$treatment, method = "radix"), ]
row.names(res) <- NULL

# Write the table ------------------------------------------------------------
dir.create("results", showWarnings = FALSE)
write.csv(res, out_file, row.names = FALSE, quote = FALSE)

cat("\nWrote", out_file, "with", nrow(res), "rows from",
    nrow(keys), "variable x stage combinations.\n")
