import pandas as pd
import requests
import io
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm

console = Console()

def load_data():
    url = 'https://drive.google.com/uc?id=1AWPf-pJodJKeHsARQK_RHiNsE8fjPCVK&export=download'
    resp = requests.get(url)
    return pd.read_csv(io.StringIO(resp.text))

print("LOADING YOUR 1000 EMPLOYEE RECORDS...")
df = load_data()
print(f"Loaded {df.shape[0]} rows × {df.shape[1]} columns")

def show_preview(df, cols):
    table = Table(title="YOUR DATA PREVIEW")
    for col in cols[:6]: 
        table.add_column(col, style="cyan")
    for _, row in df.head(5).iterrows():
        table.add_row(*[str(row.get(c, '')) for c in cols[:6]])
    console.print(table)

print("\nAVAILABLE COLUMNS:")
for i, col in enumerate(df.columns):
    print(f"  {i+1}. {col}")

selected = []
while True:
    choice = Prompt.ask("\nEnter column you want to fetch (or 'done')", default="done")
    if choice.lower() == 'done':
        break
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(df.columns) and df.columns[idx] not in selected:
            selected.append(df.columns[idx])
            print(f"Added: {df.columns[idx]}")
        else:
            print("Invalid or already selected")
    except:
        print("Enter a number from Available Columns")

if selected:
    print(f"\nSELECTED COLUMNS: {selected}")
    show_preview(df, selected)
    
    if Confirm.ask("Save as clean_employees.csv?"):
        df[selected].to_csv('clean_employees.csv', index=False)
        print("SAVED! Check clean_employees.csv")
else:
    print("👋 No columns selected")