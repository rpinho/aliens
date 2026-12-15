# Do the Gaia data support a foreground star?

The two DESI targets with possible redshifted oxygen are both coincident with catalogued optical sources. A line-emitting galaxy could overlap the light of a foreground star. No result below locates the emitter inside the DESI fiber.

| DESI feature | Gaia ID from imaging | Gaia DR3 result |
| --- | --- | --- |
| 8012 Å | 2537169058718372992 | Position only. No measured parallax or proper motion in the queried releases. The combined classifier strongly favors a star (score 0.996). |
| 8378.4 Å | 4419500147626172544 | Parallax 2.44 ± 1.18 mas. Proper motions −3.67 ± 1.67 and +1.08 ± 1.82 mas/yr. Star and quasar classifier scores of 0.429 and 0.571. |

The second source is worth following up. Using the Gaia DR3 correlations, the quadratic discrepancy from zero parallax and zero motion is 11.88 for three components. The nominal Gaussian tail is 0.0078. Motion alone gives 4.85 for two components, nominal tail 0.088. This uses the raw catalog covariance without zero-point, faint-source, blend or selection corrections. It is a diagnostic, not a probability that the object is a star. The much brighter moving neighbor about six arcseconds away has ID 4419500147626173056 and is excluded. Catalog classifications describe light in the aperture. They cannot assign each emission line to a specific object.

I matched the Legacy Survey DR9 [reference IDs](https://d.legacysurvey.org/dr9/files/) and checked coordinates in both [Gaia Archive](https://gea.esac.esa.int/archive/) releases. The same-ID positions agree within 0.004 arcsec. Do not use that agreement as a new proper motion measurement. Each CSV has a companion URL containing its exact ADQL query. Run `python3 check.py` offline with NumPy and SciPy. The next useful evidence would be spatially resolved spectra showing whether the redshifted lines have a different centroid from the stellar light.

Data credit to ESA/Gaia/DPAC and the DESI Legacy Imaging Surveys.
