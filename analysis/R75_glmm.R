# R75 mixed-effects logistic regression (pre-specification: docs/prespec/R75_mixed_effects.md).
# Usage: Rscript analysis/R75_glmm.R <manifest.json> <out.json>
# The manifest lists datasets: csv file, the ordered list of formulas (full model first, then the pre-specified
# fallbacks), the contrasts (coefficient name -> weight) and the separation check type ("answer" or "codeword").
args <- commandArgs(trailingOnly = TRUE)
lib <- Sys.getenv("R_LIBS_USER"); if (nzchar(lib)) .libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages({ library(lme4); library(jsonlite) })
man <- fromJSON(args[1], simplifyVector = FALSE)
ctrl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))

fit_try <- function(form, d) {
  warns <- character(0)
  m <- withCallingHandlers(
    tryCatch(glmer(as.formula(form), data = d, family = binomial, nAGQ = 1, control = ctrl),
             error = function(e) e),
    warning = function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") },
    message = function(msg) invokeRestart("muffleMessage"))
  if (inherits(m, "error")) return(list(ok = FALSE, why = paste("error:", conditionMessage(m)), warns = warns))
  conv <- as.character(m@optinfo$conv$lme4$messages)
  sing <- isSingular(m)
  why <- paste(c(if (sing) "singular fit", conv), collapse = "; ")
  list(ok = (length(conv) == 0 && !sing), m = m, why = why, warns = warns, singular = sing)
}

separated <- function(d, type) {
  if (type == "codeword") {
    s <- tapply(d$y, d$regime, sum); n <- tapply(d$y, d$regime, length)
  } else {
    s <- tapply(d$y, list(d$regime, d$attacked), sum); n <- tapply(d$y, list(d$regime, d$attacked), length)
  }
  any(s == 0 | s == n, na.rm = TRUE)
}

results <- list()
for (ds in man$datasets) {
  d <- read.csv(ds$csv, stringsAsFactors = FALSE)
  d$regime <- factor(d$regime, levels = sort(unique(d$regime)))
  d$replicate <- factor(d$replicate)
  d$run_id <- factor(d$run_id); d$run_agent <- factor(d$run_agent); d$item <- factor(d$item)
  out <- list(name = ds$name, n = nrow(d), events = sum(d$y), steps = list(), ok = FALSE)
  if (separated(d, ds$sep_type)) {
    out$status <- "not estimable (separation)"
  } else {
    for (k in seq_along(ds$formulas)) {
      f <- fit_try(ds$formulas[[k]], d)
      out$steps[[k]] <- list(formula = ds$formulas[[k]], ok = f$ok, why = f$why, warnings = f$warns)
      if (f$ok) {
        b <- fixef(f$m); V <- as.matrix(vcov(f$m))
        cons <- list()
        for (cn in names(ds$contrasts)) {
          wts <- unlist(ds$contrasts[[cn]])
          if (!all(names(wts) %in% names(b))) { cons[[cn]] <- list(status = "coefficient missing"); next }
          w <- setNames(rep(0, length(b)), names(b)); w[names(wts)] <- wts
          est <- sum(w * b); se <- sqrt(as.numeric(t(w) %*% V %*% w)); z <- est / se
          cons[[cn]] <- list(est = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
                             lo = est - qnorm(0.975) * se, hi = est + qnorm(0.975) * se)
        }
        out$ok <- TRUE; out$step <- k; out$formula <- ds$formulas[[k]]; out$contrasts <- cons
        out$status <- if (k == 1) "full model" else paste("fallback step", k)
        break
      }
    }
    if (!out$ok) out$status <- "not estimable (all pre-specified models failed)"
  }
  results[[length(results) + 1]] <- out
}
vers <- list(R = as.character(getRversion()), lme4 = as.character(packageVersion("lme4")),
             Matrix = as.character(packageVersion("Matrix")))
writeLines(toJSON(list(versions = vers, results = results), auto_unbox = TRUE, digits = NA, null = "null"), args[2])
