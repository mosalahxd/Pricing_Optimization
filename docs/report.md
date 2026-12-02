# Pricing Optimization Report

## 1. Problem Setup

### 1.1 Objective

A retailer wants to choose the selling price of a product to earn as much revenue as possible. Raising the price earns more per sale but lowers the number of units sold, so the best price lies somewhere in between.

We choose the price $p$ that maximizes revenue:

$$\max_{p} \; R(p) = p \cdot d(p)$$

### 1.2 Demand Model

Demand is estimated from a real dataset (*Retail Price Optimization*, Kaggle), using the product `watches7`. A straight line was fitted to the observed (price, quantity sold) data.
Demand is assumed linear in price:

$$d(p) = a - bp$$

Substituting into the objective gives:

$$R(p) = ap - bp^2$$

| Parameter | Value | Meaning |
|---|---|---|
| $a$ | 62.458 | Demand at a price of zero (intercept) |
| $b$ | 0.1708 | Units of demand lost per unit increase in price (slope) |

### 1.3 Constraints

- **Price bounds:** $p_{\min} \le p \le p_{\max}$. The retailer cannot sell below a minimum price or above a maximum price.
- **Non-negative demand:** $d(p) \ge 0$. You cannot sell a negative number of units.

---

## 2. Key Insights from the Analysis

### 2.1 Original Model

- The second derivative of revenue is constant and negative, so revenue is **concave**:

$$R'(p) = a - 2bp, \qquad R''(p) = -2b \approx -0.3416 < 0$$

- Maximizing a concave function over a convex feasible set (linear constraints) is a **convex optimization problem**, so any local optimum is also the global optimum. CVXPY confirms this: the revenue is concave and the problem is DCP.
- The optimal price is **182.85**, with demand of **31.23** units and a maximum revenue of **5710.30**.

### 2.2 Non-Convex Modification

- A quadratic term was added to the demand function, with $c = 0.0002$:

$$d(p) = a - bp + cp^2, \qquad R(p) = ap - bp^2 + cp^3$$

- The second derivative now depends on the price and changes sign:

$$R''(p) = -2b + 6cp, \qquad R''(p) = 0 \;\Rightarrow\; p = \frac{b}{3c} \approx 284.6$$

  Revenue is concave below this price and convex above it, so it is **neither convex nor concave**.
- the modified problem is **not DCP**, because the cubic term has unknown curvature, and the constraint $d(p) \ge 0$ is a convex function bounded below, which is not an allowed form. CVXPY therefore refuses to solve it.
- Over the data range the revenue curve **rises steadily with price** and has no interior peak. The non-convexity appears as a change in curvature, not as multiple local optima.

### 2.3 Restored Convex Model

- The added non-linear term was removed, which returns the original linear demand and the revenue function $R(p) = ap - bp^2$.
- The results are **identical to the original model** (price 182.85, revenue 5710.30), and the problem is DCP again, so the global optimum is guaranteed.

### 2.5 Main Takeaways

- **Convexity and global optimality:** Because revenue is concave and the constraints are linear, the optimum found is guaranteed to be the global one. No restarts or extra checks are needed.
- **Effect of the non-linear term:** One extra term is enough to make the model non-DCP, so the CVXPY solver can no longer be used and the guarantee of a global optimum is lost. In this particular case the revenue curve still rises over the data range, so no extra local optimum appears.
- **Role of the constraints:** The optimum sits inside the allowed range. The unconstrained peak of the revenue curve is at $p = a/(2b) \approx 182.85$, which lies between $p_{\min}$ and $p_{\max}$, and demand is still positive at $p_{\max}$. So none of the constraints is active, and the solution is simply the peak of the revenue curve.
- **Limitations:** The demand fit is moderate ($R^2 = 0.60$) and based on a small sample, and real demand may not be linear. The results should be read as illustrative rather than as a precise pricing recommendation.

---

## 3. Visualizations: Price vs. Revenue

### 3.1 Data and Fitted Demand

![Data, convex hull and fitted demand](../imagesdata_and_hull.png)

*Figure 1. Observed quantity sold against price for `watches7` (black dots), the convex hull of the points (red), and the fitted linear demand line (teal).*

The fitted line slopes downward, as expected: higher prices go with fewer units sold. The scatter around the line is wide, which matches the moderate $R^2$ of 0.60.

### 3.2 Revenue in the Three Cases

![Revenue vs. price for the three models](../images/pricing_visualization.png)

*Figure 2. Revenue against price for the original, non-convex, and restored models, on shared axes. Black dots are the observed revenue ($p \cdot q$) from the data, and red dots mark the optimal price in the two solved cases.*

- **Original (convex):** Revenue forms a concave arch with its peak at a price of 182.85 (revenue about 5710), near the lower end of the price range. Beyond the peak, demand falls faster than the price rises, so revenue declines.
- **Non-convex:** The curve rises across the whole range, from roughly 6,600 to roughly 9,500, and bends from concave to convex around $p \approx 285$. It has no interior optimum, and it lies well above the original curve because the added term inflates predicted demand.
- **Restored (convex):** The curve is identical to the original, with the same optimum.

Comparing the panels shows that the shape of the model decides whether the optimization is well behaved: the two concave cases have a clear, guaranteed peak, while the non-convex case loses that structure.

---

## 4. Conclusion

This project showed how the shape of a pricing model determines whether its optimum can be trusted. A linear demand model gives a concave revenue function, a convex problem, and a guaranteed global optimum at a price of about 182.85. Adding a non-linear term breaks the DCP rules and removes that guarantee, and removing the term restores it.