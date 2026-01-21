import requests
import time

# ------------------------
# CONFIGURATION
# ------------------------
fasta_file = "P04637.fasta"
email = "johangeosy23768@gmail.com"
program = "blastp"
database = "uniprotkb_swissprot"
stype = "protein"  # <-- THIS IS REQUIRED FOR PROTEIN SEQUENCES
result_file = "ebi_blast_result.txt"

# ------------------------
# READ SEQUENCE
# ------------------------
with open(fasta_file, "r") as f:
    sequence = f.read().strip()

print("Sequence to submit:")
print(sequence)
print("-" * 50)

# ------------------------
# 1. Submit job
# ------------------------
submit_url = "https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/run/"

data = {
    "email": email,
    "program": program,
    "database": database,
    "sequence": sequence,
    "stype": stype  # <-- add this
}

response = requests.post(submit_url, data=data)
if response.status_code != 200:
    raise Exception(f"Failed to submit job: {response.status_code} - {response.text}")

job_id = response.text.strip()
print(f"Job submitted! Job ID: {job_id}")

# ------------------------
# 2. Poll job status
# ------------------------
status_url = f"https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/status/{job_id}"

while True:
    time.sleep(5)
    status_response = requests.get(status_url)
    status = status_response.text.strip()
    print(f"Job status: {status}")
    
    if status == "FINISHED":
        break
    elif status in ["ERROR", "FAILURE", "NOT_FOUND"]:
        raise Exception(f"Job failed with status: {status}")
    



# ------------------------
# 3. Retrieve results
# ------------------------

# OPTIONAL: list result types
types_url = f"https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/resulttypes/{job_id}"
print("Available result types:")
print(requests.get(types_url).text)

# Fetch BLAST output
result_url = f"https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/result/{job_id}/out"
result_response = requests.get(result_url)

if result_response.status_code == 200:
    with open(result_file, "w") as f:
        f.write(result_response.text)
    print(f"BLAST results saved to {result_file}")
else:
    raise Exception(
        f"Failed to retrieve results: {result_response.status_code} - {result_response.text}"
    )
