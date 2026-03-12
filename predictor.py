import pandas as pd


class CollegePredictor:

    def __init__(self):
        df = pd.read_csv("college_cutoffs.csv")

        df.columns = df.columns.str.strip()
        df["Branch"] = df["Branch"].astype(str).str.strip()
        df["College"] = df["College"].astype(str).str.strip()
        df["Location"] = df["Location"].astype(str).str.strip()

        self.branch_index = {}

        for _, row in df.iterrows():
            key = row["Branch"].lower()

            if key not in self.branch_index:
                self.branch_index[key] = []

            self.branch_index[key].append({
                "College": row["College"],
                "Branch": row["Branch"],
                "Location": row["Location"],
                "cutoffs": {
                    col: row[col]
                    for col in df.columns
                    if col not in ["CETCode", "College", "Branch", "Location"]
                }
            })

    def find_matching_branch(self, branch):
        branch = branch.lower().strip()
        for b in self.branch_index:
            if branch in b or b in branch:
                return b
        return None

    def estimate_tier(self, cutoff):
        if cutoff <= 2000:
            return 1
        elif cutoff <= 6000:
            return 2
        return 3

    def predict(self, rank, category, branch, top_n=8):

        matched_branch = self.find_matching_branch(branch)
        if not matched_branch:
            return []

        results = []

        for row in self.branch_index[matched_branch]:

            if category not in row["cutoffs"]:
                continue

            cutoff = row["cutoffs"][category]
            if pd.isna(cutoff):
                continue

            cutoff = int(cutoff)

            ratio = rank / cutoff

            if ratio <= 0.7:
                chance = 90
            elif ratio <= 0.9:
                chance = 75
            elif ratio <= 1.0:
                chance = 60
            elif ratio <= 1.1:
                chance = 40
            else:
                chance = 20

            tier = self.estimate_tier(cutoff)

            if chance >= 75:
                label = "SAFE"
            elif chance >= 40:
                label = "TARGET"
            else:
                label = "DREAM"

            results.append({
                "college": row["College"],
                "branch": row["Branch"],
                "location": row["Location"],
                "tier": tier,
                "chance_percent": chance,
                "admission_type": label
            })

        results.sort(key=lambda x: (-x["chance_percent"], x["tier"]))

        return results[:top_n]
