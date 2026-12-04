# Formulas

## Wilson interval
centre = (p + z^2/(2n)) / (1 + z^2/n)
half = z * sqrt(p(1-p)/n + z^2/(4n^2)) / (1 + z^2/n)
bounds = centre +/- half, clipped to [0, 1]

## reruns_needed
reruns_needed(p, confidence) = ceil(round(ln(1-confidence) / ln(1-p), 9))

## red_probability
red_probability(p, attempts) = p ** attempts

## suite_green_probability
suite_green_probability(rates, attempts) = product of (1 - p ** attempts)

## jaccard
jaccard(a, b) = |a & b| / |a | b|, None if union empty

## week_start
Monday on or before the given date.
