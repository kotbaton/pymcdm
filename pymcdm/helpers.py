# Copyright (c) 2024-2026 Andrii Shekhovtsov
# Copyright (c) 2022-2026 Bartłomiej Kizielewicz

from typing import Callable, Iterable

import numpy as np

from collections import Counter

from . import normalizations

__all__ = [
    'rankdata',
    'rrankdata',
    'correlation_matrix',
    'normalize_matrix',
    'leave_one_out_rr',
    'param_sensitivity'
]


def rankdata(a, reverse=False):
    """
    Assign ranks to data in vector `a`.

    Ranks begin at 1. Tied elements get average rank (see Examples below).

    Ranking starts from smaller values, e.g. the smaller element get
    the first position. The `reverse` argument reverse posisions, e.g.
    the largest element get first position.

    Parameters
    ----------
    a : iterable
        The array of values to be ranked.

    reverse : bool, optional
        If True, larger elements get first posisions in ranking.
        If False, smaller elements get first positions in ranking.

    Returns
    -------
    ndarray
        An array of rank scores for the input data.

    Examples
    --------
    >>> from pymcdm.helpers import rankdata
    >>> rankdata([0, 3, 2, 5])
    array([1., 3., 2., 4.])
    >>> rankdata([0, 3, 2, 5], reverse=True)
    array([4., 2., 3., 1.])
    >>> rankdata([0, 3, 2, 3])
    array([1. , 3.5, 2. , 3.5])
    >>> rankdata([0, 3, 2, 3], reverse=True)
    array([4. , 1.5, 3. , 1.5])
    """
    c = Counter(a)
    rv = {}
    i = 1
    for k in sorted(c.keys(), reverse=reverse):
        if c[k] == 1:
            rv[k] = i
            i += 1
        else:
            v = c[k]
            rv[k] = (2*i + v - 1)/2
            i += v
    return np.array([rv[k] for k in a], dtype='float')


def rrankdata(a):
    """Alias to `rankdata(a, reverse=True)`. See `rankdata` for details."""
    return rankdata(a, reverse=True)


def correlation_matrix(rankings, method, columns=False):
    """ Creates a correlation matrix for given vectors from the numpy array.

        Parameters
        ----------
            rankings : ndarray
                Vectors for which the correlation matrix is to be calculated.

            method : callable
                Function to calculate the correlation matrix.

            columns: bool
                If the column value is set to true then the correlation matrix will be calculated for the columns.
                Otherwise the matrix will be calculated for the rows.

        Returns
        -------
            ndarray
                Correlation between two rankings vectors.
    """
    rankings = np.array(rankings)
    if columns:
        rankings = rankings.T
    n = rankings.shape[0]
    corr = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            corr[i, j] = method(rankings[i], rankings[j])
    return corr


def normalize_matrix(matrix: np.ndarray | list | tuple,
                     method: Callable | Iterable[Callable] | str | Iterable[str],
                     criteria_types: None | Iterable[int]) -> np.ndarray:
    """ Normalize each column in `matrix`, using `method`normalization
        function according to `criteria_types`.

        Parameters
        ----------
            matrix : np.ndarray | list | tuple
                Decision matrix representation.
                The rows are considered as alternatives and the columns are considered as criteria.

            method : Callable or Iterable[Callable] or str or Iterable[str]
                Function or Functions which should be used to normalize `matrix` columns.
                Functions should match signature `foo(x, cost)`, where `x` is
                a vector which would be normalized and `cost` is a bool variable
                which says if `x` is a cost or profit criteria. In case of providing
                list or tuple of the functions, number of functions should be
                the same as number of criteria in `matrix` (columns) and same as
                the lenght of the `criteria_types`.

            criteria_types : None or Iterable[int]
                Describes criteria types.
                1 if criteria is profit and -1 if criteria is cost for each criteria in `matrix`.
                If None all criteria are considered as profit

        Returns
        -------
            ndarray
                Normalized copy of the input matrix.

        Raises
        ------
            ValueError
                If `criteria_types` and `matrix` has different number of criteria.
    """
    matrix = np.asarray(matrix, dtype='float')

    if isinstance(method, str):
        method_name = method if method.endswith('_normalization') else f'{method}_normalization'
        method = getattr(normalizations, method_name)
        method = (method,) * matrix.shape[1]

    if criteria_types is None:
        criteria_types = np.ones(matrix.shape[1])
    else:
        criteria_types = np.array(criteria_types, dtype='int')
        if np.any(np.logical_and(criteria_types != 1, criteria_types != -1)):
            raise ValueError('Types should include only values 1 or -1.')

    if matrix.shape[1] != len(criteria_types):
        raise ValueError(f'Matrix has {matrix.shape[1]} criteria, criteria_types has {len(criteria_types)}. However, those values should be equal.')
    if isinstance(method, Iterable) and matrix.shape[1] != len(method):
        raise ValueError(f'Matrix has {matrix.shape[1]} criteria, but method has {len(method)}. Those values should be equal.')

    if callable(method):
        method = (method,) * matrix.shape[1]

    elif isinstance(method, Iterable) and all(isinstance(m, str) for m in method):
        method = [getattr(normalizations, m if m.endswith('_normalization') else f'{m}_normalization')
                  for m in method]

    elif not isinstance(method, Iterable):
        raise ValueError(f'Method type is {type(method)}, which is unsupported.')

    nmatrix = matrix.astype('float')
    for i, (crit_type, met) in enumerate(zip(criteria_types, method)):
        if crit_type == 1:  # If profit
            nmatrix[:, i] = met(matrix[:, i], cost=False)
        else:
            nmatrix[:, i] = met(matrix[:, i], cost=True)
    return nmatrix


def leave_one_out_rr(method, matrix, weights, types,
                     corr_function,
                     ideal_corr_value=1,
                     only_rr=True):
    """ Function which implements the procedure similar to leave one out cross
        validation. This function calculates N rankings from N decision
        matrices created by removing one of N alternatives from original one.
        This function returns the array of rankings build in following way:
        [original_ranking, w/o A1, w/o A2, ..., w/o AN, original_ranking].

        This function will insert in the ranking value 0 instead of removed
        alternative position. E.g. original ranking is [1, 2, 3, 4], ranking
        without A1 will looks like [0, 1, 2, 3].

        This function main purpose is to prepare data for rankings_flow
        visualization function.

        Parameters
        ----------
            method : MCDA_method
                MCDA method which should be used to calculate rankings.

            matrix : ndarray
                Decision matrix / alternatives data.
                Alternatives are in rows and Criteria are in columns.

            weights : ndarray
                Criteria weights. Sum of the weights should be 1. (e.g. sum(weights) == 1)

            types : ndarray
                Array with definitions of criteria types:
                1 if criteria is profit and -1 if criteria is cost for each criteria in `matrix`.

            corr_function : Callable
                Correlation function to calculate correlation value between
                rankings.

            ideal_corr_value : float
                Correlation value for ideal ranking. Default is 1. Use it if
                correlation function you use has different value for two same
                rankings (e.g. 0).

            only_rr : bool
                Include in returned collections only rankings in which 
                rank reversal occurs. If rank reversal do not occured the list
                of two original rankings will be returned. Default is True.

        Returns
        -------
            rankings : ndarray
                Matrix of rankings obtained when removing different
                alternatives. Instead of removed alternatives 0 is placed.

            correlations : list
                List of correlation values calculated for rankings in
                `rankings` matrix.

            labels : list
                Names of the created rankings. It will looks like ['None', 
                'w/o A_1', 'w/o A_2', ... 'None'], where 'w/o A_i' means that
                this ranking was build without alternative A_i.

        Examples
        --------
        >>> import numpy as np
        >>> import pymcdm as pm
        >>> matrix = np.array([
        ...     [1, 9, 3, 4, 2],
        ...     [3, 2, 1, 6, 1],
        ...     [4, 6, 3, 2, 1],
        ...     [1, 2, 3, 4, 7],
        ...     [3, 2, 4, 5, 1]
        ... ])
        >>> topsis = pm.methods.TOPSIS()
        >>> weights = np.ones(5)/5
        >>> types = np.ones(5)
        >>> rankings, cors, labels = leave_one_out_rr(
        ...         topsis,
        ...         matrix,
        ...         weights,
        ...         types, 
        ...         pm.correlations.weighted_spearman,
        ...         only_rr=False)
        >>> print(labels)
        ['None', 'w/o $A_{1}$', 'w/o $A_{2}$', 'w/o $A_{3}$', 'w/o $A_{4}$', 'w/o $A_{5}$', 'None']
        >>> print(np.round(cors, 4))
        [1.   0.72 0.88 0.52 0.72 1.   1.  ]
        >>> print(rankings)
        [[2. 5. 3. 4. 1.]
         [0. 4. 1. 3. 2.]
         [2. 0. 4. 3. 1.]
         [3. 2. 0. 4. 1.]
         [1. 4. 3. 0. 2.]
         [1. 4. 2. 3. 0.]
         [2. 5. 3. 4. 1.]]

    """
    true_pref = method(matrix, weights, types)
    true_rank = method.rank(true_pref)

    rr_ranks = [(None, true_rank)]
    corr_values = [ideal_corr_value]

    for i in range(matrix.shape[0]):
        indices = list(range(i)) + list(range(i + 1, matrix.shape[0]))

        matrix1 = matrix[indices]

        pref = true_pref[indices]
        pref1 = method(matrix1, weights, types)

        rank = method.rank(pref)
        rank1 = method.rank(pref1)

        cr = corr_function(rank, rank1)
        rank1 = list(rank1)
        rank1.insert(i, 0)

        if only_rr:
            if cr != ideal_corr_value:
                rr_ranks.append((i, rank1))
                corr_values.append(cr)
        else:
            rr_ranks.append((i, rank1))
            corr_values.append(cr)

    rr_ranks.append((None, true_rank))
    removed_alts, rankings = zip(*rr_ranks)
    labels = [f'w/o $A_{{{i + 1}}}$' if i is not None else 'None'
              for i in removed_alts]
    corr_values.append(ideal_corr_value)

    return np.array(rankings), corr_values, labels


def param_sensitivity(Method,
                      matrix: np.ndarray,
                      weights: np.ndarray,
                      types: np.ndarray,
                      param_name: str,
                      param_values: list | np.ndarray,
                      **init_kwargs):
    """
    Perform sensitivity analysis on a specified parameter of an MCDA method.

    Parameters
    ----------
    Method : MCDA_Method
        The MCDA method class to be analyzed.
    matrix : np.ndarray
        The decision matrix.
    weights : np.ndarray
        The weights for the criteria.
    types : np.ndarray
        The types of criteria (1 for benefit, -1 for cost).
    param_name : str
        The name of the parameter to vary.
    param_values : list | np.ndarray
        The values to test for the specified parameter.
    **init_kwargs
        Additional keyword arguments for initializing the MCDA method (for example bounds, normalization, etc).

    Returns
    -------
        param_values : list | np.ndarray
            The parameter values tested.
        prefs : list of np.ndarray
            List of preference scores for each parameter value.
        ranks : list of np.ndarray
            List of ranks for each parameter value.

    Examples
    --------
    >>> import numpy as np
    >>> import matplotlib.pyplot as plt
    >>> import pymcdm as pm
    >>> matrix = np.array([[ 96, 145, 200],
    ...                    [100, 145, 200],
    ...                    [120, 170,  80],
    ...                    [140, 180, 140],
    ...                    [100, 110,  30]], dtype=float)
    >>> weights = np.ones(3) / 3
    >>> types = np.ones(3)
    >>> bounds = pm.methods.SPOTIS.make_bounds(matrix)
    >>> esp = np.array([100, 145, 200], dtype=float)
    >>> values, prefs, ranks = param_sensitivity(
    ...     Method=pm.methods.BalancedSPOTIS,
    ...     matrix=matrix,
    ...     weights=weights,
    ...     types=types,
    ...     param_name='alpha',
    ...     param_values=np.linspace(0, 1, 3),
    ...     bounds=bounds,
    ...     esp=esp)
    >>> print(values)
    [0.  0.5 1. ]
    >>> print(np.array(ranks))
    [[4. 3. 2. 1. 5.]
     [2. 1. 4. 3. 5.]
     [2. 1. 4. 5. 3.]]
    >>> ax = pm.visuals.ranking_flows(np.array(ranks), labels=values)
    >>> plt.show()
    """
    prefs = []
    ranks = []
    for value in param_values:
        init_kwargs[param_name] = value
        method_instance = Method(**init_kwargs)
        pref = method_instance(matrix, weights, types)
        rank = method_instance.rank(pref)
        prefs.append(pref)
        ranks.append(rank)

    return param_values, prefs, ranks
