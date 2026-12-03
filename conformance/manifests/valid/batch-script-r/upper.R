# One JSON array of strings per line in, one per line out (requires jsonlite).
library(jsonlite)
con <- file("stdin", open = "r")
while (length(line <- readLines(con, n = 1)) > 0) cat(toJSON(toupper(fromJSON(line))), "\n", sep = "")
