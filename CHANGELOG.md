# Release history

## Unreleased

* New MCDM methods, with tests and documentation:
  - R-TOPSIS (`RTOPSIS`, Robust TOPSIS) with the `make_bounds`, `expand_bounds` and `boxplot_bounds` helpers for the
    criteria domains (the last one is the domain of BP-TOPSIS) and the `clip` option. The documentation shows how
    NR-TOPSIS, the absolute mode of García-Cascales and Lamata, the domain of IE-TOPSIS and TOPSIS-RAD are obtained
    with these parameters.
  - R-VIKOR (`RVIKOR`), a rank-reversal-free VIKOR on the criteria domains.
  - Hellwig's method (`HELLWIG`, Euclidean or Mahalanobis distance, any normalization of the Euclidean variant) and
    its extension MIDIA (`MIDIA`, distances to the ideal and anti-ideal points).
  - MULTIMOORA.
  - PIV (Proximity Indexed Value).
  - CRADIS. An alternative equal to the ideal solution (e.g. a dominant alternative with equal weights) gets K+ = 1
    instead of 0 / 0; the documentation explains that K+ = 0 for the other alternatives in this case.
  - GRA (Grey Relational Analysis), with criteria with a desired value (`targets`).
  - DARP (distances to common or individual aspiration reference points).
  - RPM, the reference point method of Wierzbicki, with statistical (objective) reservation and aspiration levels,
    importance factors and the overall achievement, Lorenz quantile and OWA aggregations.
* New module `pymcdm.methods.sorting` with sorting methods, which assign alternatives to predefined ordered
  categories (numbered from 1, the worst) instead of ranking them, with tests and documentation:
  - ELECTRE TRI (`ELECTRE_TRI`): pessimistic and optimistic procedures, thresholds per profile and veto.
  - TOPSIS-Sort-B and TOPSIS-Sort-C (`TOPSIS_SORT`), based on R-TOPSIS.
  - FlowSort (`FLOWSORT`): limiting or central profiles and the positive, negative or net flow assignment rules.
* New subjective weighting methods in `pymcdm.weights.subjective`, with tests and documentation:
  - based on ordered criteria: SWARA (Step-wise Weight Assessment Ratio Analysis), PIPRECIA (PIvot Pairwise RElative
    Criteria Importance Assessment; the `comparison` argument selects comparisons with the previous criterion or with
    the first one, i.e. Simplified PIPRECIA, PIPRECIA-S) and FUCOM (FUll COnsistency Method);
  - based on optimization: BWM (Best-Worst Method, with the nonlinear and the linear `model`, and
    `get_weight_intervals()` and `get_interval_preference_degrees()` for multiple optimal solutions), BCM
    (Base-Criterion Method) and COBRAC (COmparisons Between RAnked Criteria). BWM, BCM, FUCOM and COBRAC are solved
    to their global optimum with linear feasibility problems (bisection) instead of nonlinear solvers;
  - based on grouped ranks (cards): SIMOS (Simos procedure) and SRF (revised Simos procedure);
  - rank-based: ROC, RS, RR and RE (rank order centroid, rank sum, rank reciprocal and rank exponent);
  - other: LBWA (Level Based Weight Assessment) and VIMM (Vital-Immaterial-Mediocre Method);
  - using also the decision matrix: ITARA (Indifference Threshold-based Attribute RAtio Analysis) and OWCM (Opinion
    Weight Criteria Method).

  The judgments are validated (e.g. every criterion has to be given exactly once), and changing a judgment clears
  the cached weights. New base classes: `SubjectiveWeightsBase`, `OrderedCriteriaWeightsBase`, `GroupedRanksBase`,
  `OptimizationWeightsBase` and `DecisionMatrixWeightsBase`.
* Add `psi_weights` (Preference Selection Index) to `pymcdm.weights`, with tests and documentation; the PSI index is
  `WSM(linear_normalization)` with these weights. `psi_weights` and `OWCM` raise a `ValueError` instead of returning
  negative weights when a preference variation value exceeds 1.
* New visualizations in `pymcdm.visuals`, with tests:
  - `midia_plane`: alternatives in the plane of the MIDIA closeness to the ideal point and distance from the
    anti-ideal point, with lines of equal preference, on a coloured background or as labelled lines only;
  - `flowsort_flows`: flows of an alternative against the flows of the FlowSort profiles;
  - `sorting_assignments`: categories, and optionally intervals of categories, assigned by a sorting method;
  - `weights_intervals`: intervals of weights, e.g. all optimal weights of BWM, with an optional vector of weights;
  - `simos_cards`: cards of the Simos procedure;
  - `pairwise_matrix`: heatmap of a pairwise comparison matrix, e.g. of AHP.
* Changes of the existing code:
  - `PROMETHEE_I` and `PROMETHEE_II` accept a different preference function for each criterion (a list of names),
    the Gaussian preference function (`'gaussian'`, parameter `s`) and `None` thresholds for criteria that do not
    need them, as in Brans et al. (1986). Missing thresholds, and a number of thresholds different from the number
    of criteria, raise a clear `ValueError`.
  - `AHP` has the `prioritization` argument: weights from the principal eigenvector (default) or from the geometric
    mean of rows (LLSM).
  - `matrix_validator` and `validate_decision_problem` have the `check_dominance` argument. It is disabled for sorting
    methods, which compare alternatives with profiles instead of each other.
* Fixes:
  - `AHP.get_cr()` raises `ValueError` for a missing matrix and for a matrix larger than the RI table (previously
    `AttributeError` or `IndexError`, because the exceptions were created but not raised).
  - `AHP` and `RANCOM` work when the pairwise comparison matrix is given as a list.
  - `comet_2d_plot` raises `ValueError` with a correct message for a wrong number of criteria (previously
    `UnboundLocalError`).
* Examples and documentation: user guide sections and API entries for all new methods, with references and DOIs in
  `README.md` (duplicate references were removed). The subjective weights example covers all subjective weighting
  methods (with the numerical examples of their papers, a comparison of the methods and the new plots), and a new
  example presents the sorting methods (ELECTRE TRI, TOPSIS-Sort and FlowSort) with their plots.

## Version 1.4.1

* New MCDM method, with tests and documentation:
  - TODIM (TOmada de Decisão Interativa e Multicritério).
* Add `pymcdm.__version__`, read from the installed package metadata.
* Fix COPRAS: the utility degree was calculated with an incorrect formula. **Results of COPRAS differ from
  the previous versions** (the example in the documentation was updated accordingly).
* Fix `PROMETHEE_I` and `PROMETHEE_II`: when `p` and/or `q` were provided, the preference functions were stored as
  a generator, so the second call of the same object raised `AxisError`. They are now stored as a list, and the object
  can be reused.
* Fix `LoPM.rank()`: the ranking direction was ignored because of a misnamed attribute (`reverse_ranking` instead
  of `_reverse_ranking`). The lowest merit parameter is now correctly ranked first. **Rankings of LoPM differ from
  the previous versions.**
* Fix visualizations:
  - `correlation_heatmap`: `adapt_text_colors` works with NumPy 2 (boolean index).
  - `correlation_heatmap`: the colorbar is created on the figure of the given axes, so no `UserWarning`
    and no stray pyplot figure for explicit `Figure` instances.
  - `ranking_bar`: `invert_y` argument now works.
  - `ranking_bar`: raise `ValueError` if `spacing` is too large for the number of rankings (bar width <= 0),
    instead of `ZeroDivisionError` or negative-width bars.
  - `ranking_flows`: with `better_grid=True` grid lines are drawn on the given axes.
  - `polar_plot` and `polar_weights`: fix `TypeError` when `ax` is not given (newer Matplotlib does not accept
    keyword arguments in `plt.gca()`).
* Fix error messages in validators (typos: `sameas`, `only contains`, missing space), and show indices of
  dominant/dominated alternatives in warnings as a list (`[0, 2]` instead of `[0 2]`).
* Fix examples in docstrings (they were outdated, e.g. for NumPy 2 and the current COMET API) and run them
  together with all tests: `python -m unittest` now also checks all doctests of the package.
* Fix `wsc` correlation: wrong operator precedence in the denominator (`/ 2 * (1 - min)` instead of
  `/ (2 * (1 - min))`). **Values of `wsc` differ from the previous versions.**
* `sum_normalization` allows zero values for profit criteria (zeros are still not allowed for cost criteria).
* Improve and restructure test cases for methods; add tests for TODIM, COPRAS, PROMETHEE and LoPM ranking.
* Fix equations in the documentation; update TODIM references in README; update CONTRIBUTING.md; add logo.

## Version 1.4.0

* New MCDM methods, with test and documentation:
  - LMAW (Logarithmic Methodology of Additive Weights).
  - RAFSI (Ranking of Alternatives through Functional mapping of criterion sub-intervals into a Single Interval).
  - AROMAN (Alternative Ranking Order Method Accounting for Two-Step Normalization).
  - Balanced SPOTIS (SPOTIS method's extension).
  - LOPCOW (LOgarithmic Percentage Change-driven Objective Weighting), weighting method.
* Add gray-code CO order support to COMET, with tests
* Add weighted ESP Expert for COMET evaluations.
* Add `param_sensitivity` helper for method parameter sweeps.
* Add new distance module for different metrics (Kemeny, Frobenius, draWS) with docs and tests.
* Fix zero-division issues in normalization functions.
* Small fixes in correlations, helpers and validators; various documentation updates.
* Update copyright year across the codebase.


## Version 1.3.1

* Add CSV and JSON export options to Table, MCDA_problem and MCDA_results classes.
* Add centering command to latex output of MCDA_problem, add "tab:" prefix to its label.
* Partially rewrite MCDA_results to be able to add new output format more easily.
* Change the validation of matrix and weights. Now if matrix contains dominant od dominated alternatives,
  or weights does not sum up to 1, UserWarning will be shown, instead of exception. To obey validation use
  validation=False argument in the method's call.

## Version 1.3.0

This is fairly big update, which include various improvements in code and modules structure, documentation,
implementations and so on. Two main points of the update are: `verbose` argument for MCDM methods,
which allows for easily inspect computation process for different methods, and addition of AHP and RANCOM pairwise
comparison-based subjective weighting methods.

Most of the code written for previous versions of `pymcdm` should work, however small fixes can be required.

### List of all changes:

#### New methods
- Added pairwise weighting method: RANCOM, and AHP, including examples and tests for them.
- Add RAM and LoPM methods, with documentation and tests for it.

#### New modules and changes in the structure
- Now such methods as PROMETHEE I/II and PROBID/SPROBID are implemented in separate classes.
- PROMETHEE I method is now implemented as `PROMETHEE_I` class in `pymcdm.methods.partial` module.
- Classes `RANCOM` and `AHP` are available under `pymcdm.weights.subjective`.
- New modules:
  - `pymcdm.io` - which includes classes that supports verbose output of the methods.
  - `pymcdm.validators` - which includes functions which are used for the validation of the input.
  - `pymcdm.methods.partial` - currently contains only `PROMETHEE_I` class, in future will include other partial
    ranking methods.
  - `pymcdm.weights.subjective` - module for subjective weighting method. Currently, contains AHP and RANCOM
    implementations.

#### Changes related to the usage of MCDM method
- Now, all additional arguments besides decision matrix, weights and types are provided in the constructor, not in 
  the call.
- Two new arguments to the call:
  - `verbose=True` - to return all intermediate results. See example in README for this. Results then can be represented
    as formatted string or as LaTeX code.
  - `validation=False` - to disable input data validation. Use it if you absolutely want to run the method on this data,
    but validation does not allow you to do it.

#### Other improvements
- Rewritten validation system across most methods for improved reliability. To skip validation add `validation=False`
  to the method call.
- Update for the documentation, including various fixes and improvements, as well as new examples. This includes changes
  in the subpage structure, API and User Guide improvements.
- Improved normalization handling in `normalize_matrix`. Now normalization type can be provided as `str`.
- Add new arguments to `ranking_bar()` function.
- Removed redundant files.

## Version 1.2.1

* Add examples for the `comet_tools` to the documentation
* Add `comet_3d_esp_plot` visualization function
* Add `RAM` method and documentation for it
* Add `get_local_weights` function
* Improve `normalize_matrix` helper function
* Improve behaviour of `StructuralCOMET` class
* Update references in README.md
* Rename `comet_esp_plot` to `comet_2d_esp_plot`
* Fix bug with file writing in `manual_expert` and `triad_supported_expert`
* Fix calculation on final stage of the `COPRAS` method and improve tests accordingly
* Fix bug with `zavadsks_turkish_normalization` function
* Clean up documentation folder
* Various fixes in the documentation and docstrings

## Version 1.2.0

### General changes

* Add CONTRIBUTING.md
* Add CHANGELOG.md
* Functions `correlation_matrix` and `normalize_matrix` are moved to helpers
* Add ESP to SPOTIS implementation

### New methods

* RIM
* ERVD
* PROBID
* WSM
* WPM
* WASPAS

### Visualization changes

* Fix visuals import bug
* Add `leave_one_out_rr` helper function
* Add `rankings_flow_correlation` visualization
* Add `correlation_plot` visualization
* Add `comet_tfns` visualization
* All visualization function now returns ax or ax, cax if used
* Add colors argument to `polar_plot`
* Improve `promethee_I_graph` visualization
* Refactor and improve `ranking_flows` function

### New similarity coefficients and other correlation related changes

* WSC, WSC2 - Weights similarity coefficients
* draWS - drastic distance between rankings
* Some of the correlation coefficients got aliases, such as rs, r, rw, ws

### COMET Tools module

* Refactor evaluation of the characteristic objects in the COMET, now rate_function and expert_function are the same function
* Add bunch of Expert functions for the COMET: `MethodExpert`, `ManualExpert`, `FunctionExpert`, `CompromiseExpert`, `TriadSupportExpert`, `ESPExpert`
* Add triads consistency coefficient
* Add `StructuralCOMET` class which allows to build structural MCDA models in easy way
* Add example of the structural COMET usage
* Add examples for the most of the new Expert functions
