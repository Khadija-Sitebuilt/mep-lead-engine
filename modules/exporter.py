import pandas as pd


def export_csv(leads):

    df = pd.DataFrame(leads)

    df.drop_duplicates(inplace=True)

    df.to_csv("data/mep_leads_week1.csv", index=False)

    print("CSV exported")