# Sources and their terms

Each source allows derived tables to be shared. None needed an account.

| Source | Used for | Terms | Cite |
|---|---|---|---|
| **VIIRS Nighttime Lights V2 (VNL)**, Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. [Product page](https://eogdata.mines.edu/products/vnl/) | The product behind `viirs_*` | CC BY 4.0 | Elvidge, C.D., Zhizhin, M., Ghosh, T., Hsu, F.-C., Taneja, J. (2021). Annual time series of global VIIRS nighttime lights derived from monthly averages: 2012 to 2019. *Remote Sensing* 13(5), 922. [doi:10.3390/rs13050922](https://doi.org/10.3390/rs13050922) |
| **OpenLandMap copy of VNL**, v0.4, Zenodo | Files for 2012 to 2021 and 2024 | CC BY 4.0 | Hengl, T. (2025). Annual time series of global VIIRS nighttime lights for 2000–2024 [doi:10.5281/zenodo.17294744](https://doi.org/10.5281/zenodo.17294744), latest version at [10.5281/zenodo.7750174](https://doi.org/10.5281/zenodo.7750174) |
| **WorldPop Global 2015 to 2030 covariates**, VIIRS night lights, University of Southampton | Files for 2022 and 2023, the check for 2015 to 2021, the land mask | CC BY 4.0 | Woods, T., McKeen, T., Cunningham, A. et al. (2025). WorldPop high resolution, harmonised annual global geospatial covariates. [doi:10.5258/SOTON/WP00772](https://doi.org/10.5258/SOTON/WP00772) |
| **Harmonised global night-time lights 1992 to 2024**, version 10, figshare | `harmonized_*` | CC BY 4.0 | Li, X., Zhou, Y., Zhao, M., Zhao, X. (2020). A harmonized global nighttime light dataset 1992–2018. *Scientific Data* 7, 168. [doi:10.1038/s41597-020-0510-y](https://doi.org/10.1038/s41597-020-0510-y). Data: [doi:10.6084/m9.figshare.9828827.v10](https://doi.org/10.6084/m9.figshare.9828827.v10) |
| **dubai-from-space**, Taza | The 1 km grid and built-up surface | CC BY 4.0 | [github.com/taza-ae/dubai-from-space](https://github.com/taza-ae/dubai-from-space) |
| **GHSL GHS-BUILT-S R2023A**, European Commission, Joint Research Centre (through dubai-from-space) | Classes by when the ground was built up | CC BY 4.0, © European Union | [doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA](https://doi.org/10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA) |

Changes made: rasters were cut to the Dubai box, sampled on a 1 km grid, masked to land and summed by year.

On what the sensor can see: Kyba, C.C.M. et al. (2017). Artificially lit surface of Earth at night increasing in
radiance and extent. *Science Advances* 3(11), e1701528.
[doi:10.1126/sciadv.1701528](https://doi.org/10.1126/sciadv.1701528)

## Looked at and not used

- **NASA Black Marble (VNP46A3, VNP46A4)** and **EOG's own yearly and monthly files**: behind a login. That is why there
  is no monthly series here.
- **OpenLandMap 2000 to 2011**: modelled backwards from later years, not measured by VIIRS.
