Germany's warmest year since 1881 was 2024, with an average temperature of 10.9°C, and nine of the ten warmest years from 1881 to 2025 came in 2014 or later. This dataset gives the average temperature and rainfall of every year since 1881, and sunshine, hot days, summer days, frost days and ice days since 1951, for Germany and its states.

## What stands out

- **The last ten years averaged 10.2°C, against 7.8°C in 1881 to 1910.** The last year cooler than the 1961 to 1990 average of 8.2°C was 2010.
- **Hot days have overtaken ice days.** Over the last ten years Germany averaged 12 days a year that reached 30°C and 11 that stayed below freezing all day. From 1961 to 1990 it was 4 and 26.
- **Frost is retreating.** Germany had 97 frost days a year in 1951 to 1960 and 73 over the last ten years. The fewest came in 2024: 52.
- **All 13 states with their own figures have warmed by a similar amount**, between 1.5 and 1.9°C from 1881–1910 to 1996–2025. Saarland and Bavaria are at the top of that narrow range.

## Data

- `data/climate.csv`: one row per region and year, 1881 to 2025, with average temperature, the difference from the region's own 1961 to 1990 average, rainfall, sunshine hours, hot days (30°C or more), summer days (25°C or more), frost days (below 0°C at some point) and ice days (below 0°C all day).
- `data/regions.csv`: which federal states each region covers.

## Caveats

- **Berlin, Hamburg and Bremen have no figures of their own.** They appear only inside two combined regions, Brandenburg and Berlin, and Lower Saxony, Hamburg and Bremen. A third combined region joins Thuringia and Saxony-Anhalt. The combined regions overlap the single states, so do not add or average the rows: for the country, use the Germany row.
- **A cooler state is not a state that has warmed less.** Averages depend on height as well as latitude: Bavaria, much of it high ground, is the coolest. To compare states, use the difference from each one's own 1961 to 1990 average.
- **Every figure is an average over the region's whole area**, so a city or valley can have many more hot days than its state.
- **How much Germany has warmed depends on the method.** The weather service's figures [put the rise from 1881 to 2025 at 2.5°C](https://www.umweltbundesamt.de/system/files/medien/384/bilder/dateien/4_Tab_Lineare-Trends-Lufttemperatur_2026-03-30.pdf) with a curve that follows the recent speeding up, and at 1.9°C with a straight line.
- The current year is left out until it is complete.

## Source and licence

Source: Deutscher Wetterdienst (DWD), Germany's national weather service, [annual regional averages](https://opendata.dwd.de/climate_environment/CDC/regional_averages_DE/annual/), retrieved 23 December 2026. [Free to use](https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with credit to Deutscher Wetterdienst. DataHub joined the seven files into one table, translated the region names and calculated the difference from the 1961 to 1990 average.

## Upkeep

Updated annually. A new year should arrive in January; a job checks every month, rebuilds the files and publishes them if they pass a data check. The figures quoted above run to 2025.
