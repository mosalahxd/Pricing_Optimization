# # ***Pricing Optimization Task***

# **1. Introduction**
# 
# The goal is to find the price that maximizes revenue while satisfying price and demand constraints.
# 
#  We study the original model, a non-convex modification, and a restored convex optimization model.
# 
# The demand function is estimated from a real dataset (*Retail Price Optimization*, Kaggle).

# **2. Import Libraries**
# 
# NumPy for numerical calculations, pandas for the dataset, CVXPY for convex optimization, Matplotlib for visualization, SciPy for the convex hull.

# %pip install numpy pandas cvxpy matplotlib scipy


import cvxpy as cp
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import ConvexHull

# **2.1 Dataset and Demand Estimation**
# 
# We use product `watches7` from the *Retail Price Optimization* dataset (Kaggle).
# 
# The observed data points form a discrete non-convex set. We use a Convex Hull algorithm to construct the smallest convex set containing all observed points.
# 
# Separately, we estimate a linear demand function using least-squares fitting. The resulting revenue function is concave, allowing the pricing problem to be formulated as a convex optimization problem.

df = pd.read_csv("data/retail_price.csv")       
d = df[df["product_id"] == "watches7"]
P, Q = d["unit_price"].values, d["qty"].values
P_MIN, P_MAX = P.min(), P.max()

slope, intercept = np.polyfit(P, Q, 1)
a, b = intercept, -slope                    # d(p) = a - b p
print(f"d(p) = {a:.3f} - {b:.4f} p   (R^2 = {np.corrcoef(P, Q)[0,1]**2:.2f})")

plt.figure(figsize=(6, 4))
pts = np.column_stack([P, Q])
hull = ConvexHull(pts)
print(f"Number of unique points: {len(np.unique(pts, axis=0))}")
print(f"Number of convex hull vertices: {len(hull.vertices)}")
print(f"Convex hull area: {hull.volume:.2f}") 



for i, s in enumerate(hull.simplices):
    plt.plot(pts[s, 0], pts[s, 1], color="crimson", label="Convex hull" if i == 0 else None)

plt.scatter(P, Q, color="black", label="Data")
plt.plot(P, a - b*P, color="teal", label="Fitted demand")
plt.xlabel("Price"); plt.ylabel("Quantity sold"); plt.title("Data, convex hull (red) and fitted demand")
plt.legend(); plt.grid(True)
plt.tight_layout()
plt.savefig("images/data_and_hull.png", dpi=300, bbox_inches="tight"); plt.show()


# **3. Task 1 — Define the Pricing Model**
# 
# Demand decreases as price increases. Using the parameters $a > 0$ and $b > 0$ estimated from the dataset, we model linear demand $d(p)$ and expected revenue $R(p)$ as functions of price $p$:
# 
# $$d(p) = a - bp$$
# 
# $$R(p) = p\,d(p) = ap - bp^2$$
# 
# **Constraints:** Price must remain within the observed range $[p_{\min}, p_{\max}]$ while keeping demand non-negative:
# 
# $$p_{\min} \le p \le p_{\max}, \quad d(p) \ge 0$$


results = {}

p = cp.Variable(name="price")
demand = a - b*p                                 
revenue = a*p - b*cp.square(p)                   
constraints = [p >= P_MIN, p <= P_MAX, demand >= 0]   
problem = cp.Problem(cp.Maximize(revenue), constraints)
problem.solve()


results["Original"] = (float(p.value), float(demand.value), float(problem.value), problem.is_dcp())
print("Status:", problem.status)
print(f"Optimal Price: {p.value:.2f}")
print(f"Maximum Revenue: {problem.value:.2f}")
print(f"Demand: {demand.value:.2f}")


# **4. Task 2 — Determine Convexity**
# 
# **4.1 Method 1: CVXPY**
# 
# We use CVXPY to check the curvature of the revenue function and whether the optimization problem follows disciplined convex programming (DCP) rules.



print("Is revenue convex?", revenue.is_convex())
print("Is revenue concave?", revenue.is_concave())
print("Is the problem DCP?", problem.is_dcp())


# **4.2 Method 2: Second Derivative and Hessian Matrix**
# 
# For a single variable $p$, the Hessian matrix contains the second derivative of revenue $R(p) = ap - bp^2$:
# 
# $$R'(p)=a-2bp$$
# 
# $$R''(p)=-2b$$
# 
# $$H_R=[-2b]$$
# 
# Since $b>0$, the second derivative is negative, so revenue is concave. The constraints are linear, so the feasible set is convex. Maximizing a concave function over a convex feasible set is a convex optimization problem, so any local maximum is also a global maximum.


second_derivative = -2*b 
hessian = np.array([[second_derivative]])
eigenvalues = np.linalg.eigvalsh(hessian)

print("Second derivative:", second_derivative)
print("Hessian matrix:", hessian)
print("Eigenvalues:", eigenvalues)
print("Is revenue concave?", np.all(eigenvalues <= 0))
print("Hessian of negative revenue:", -hessian)
print("Is negative revenue convex?", np.all(np.linalg.eigvalsh(-hessian) >= 0))


# **5. Task 3 — Modify the Model (Non-Convexity)**
# 
# We add a nonlinear term to the demand function ($c=0.0002$).
# 
# $d(p)=a-bp+cp^2$
# 
# $R(p)=ap-bp^2+cp^3$
# 
# $R''(p)=-2b+6cp$
# 
# $R''$ changes sign at $p=b/(3c)$: concave before it and convex after it, so the revenue is neither convex nor concave. Also the constraint $d(p)\ge0$ is a convex function $\ge 0$, which violates the DCP rules.



c = 0.0002                                          

p_nc = cp.Variable(name="non_convex_price")
demand_nc = a - b * p_nc + c *cp.square(p_nc)          
revenue_nc = a*p_nc - b*cp.square(p_nc) + c*cp.power(p_nc, 3)   
constraints_nc = [p_nc >= P_MIN, p_nc <= P_MAX, demand_nc >= 0]
problem_nc = cp.Problem(cp.Maximize(revenue_nc), constraints_nc)

print(f"Minimum price: {P_MIN:.2f}")
print(f"Maximum price: {P_MAX:.2f}")
print(f"Minimum quantity: {a - b * P_MIN + c * P_MIN ** 2:.2f}")
print("—" * 40)

print(f"R'' changes sign at p = {b/(3*c):.1f}")             
print(f"Second derivative of minimum price: {-2*b + 6*c*P_MIN:.4f}")
print(f"Second derivative of maximum price: {-2*b + 6*c*P_MAX:.4f}")
print("—" * 40)

print("Is the modified problem DCP?", problem_nc.is_dcp())
print("Revenue convex?", revenue_nc.is_convex())
print("Revenue concave?", revenue_nc.is_concave())


# **6. Task 4 — Restore Convexity**
# 
# We remove only the added nonlinear demand term and return to the original revenue function:
# 
# $$R_{restored}(p)=ap-bp^2$$
# 
# This is identical to the original model, which confirms that removing the non-linear term restores concavity, DCP compliance, and the guarantee of a global optimum.



p_restored = cp.Variable()

# Remove the added nonlinear term
demand_restored = a - b * p_restored                   
revenue_restored = a * p_restored - b * cp.square(p_restored)   

# Define constraints
constraints_restored = [
    p_restored >= P_MIN,                           
    p_restored <= P_MAX,                           
    demand_restored >= 0
]

# Define the optimization problem
problem_restored = cp.Problem(
    cp.Maximize(revenue_restored),
    constraints_restored
)

# Check convexity
print("Is DCP?", problem_restored.is_dcp())

# Solve the problem
problem_restored.solve()

results["Restored"] = (float(p_restored.value), float(demand_restored.value), float(problem_restored.value), problem_restored.is_dcp())

print("Optimal Price:", p_restored.value)
print("Maximum Revenue:", problem_restored.value)
print("Demand:", demand_restored.value)


# **7. Task 5 — Visualization**
# 
# We generate 500 price values and plot the revenue of each model. All plots use the same axes for a fair comparison. Black dots are the observed revenue ($p\cdot q$) from the dataset.



# Generate price values
prices = np.linspace(P_MIN, P_MAX, 500)             

# Calculate revenue for the three models
original = a * prices - b * prices**2                   
non_convex = a * prices - b * prices**2 + c * prices**3  
restored = a * prices - b * prices**2                  

# Create three plots
fig, ax = plt.subplots(1, 3, figsize=(15, 5), sharey=True)   

ax[0].plot(prices, original, color='teal')
ax[0].set_title("Original Model")

ax[1].plot(prices, non_convex, color='orange')
ax[1].set_title("Non-Convex Model")

ax[2].plot(prices, restored, color='purple')
ax[2].set_title("Restored Convex Model")

for a_ in ax:
    a_.scatter(P, P*Q, color='black', alpha=0.7, s=20, label='Observed Revenue')         
    a_.set_xlabel("Price")
    a_.set_ylabel("Revenue")
    a_.grid(True)

for a_, key in zip([ax[0], ax[2]], ["Original", "Restored"]):
    a_.scatter(results[key][0], results[key][2], color='red', s=90, zorder=5,
               label=f"Optimum: p={results[key][0]:.1f}, R={results[key][2]:.0f}")
    a_.legend()
ax[1].legend()

print("Red dots mark the optimal price and revenue for each model.\nThe original and restored models yield the same optimum")
plt.tight_layout()
plt.savefig("images/pricing_visualization.png", dpi=300)
plt.show()



