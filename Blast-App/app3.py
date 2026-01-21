import requests
import time
import os

# ------------------------
# CONFIGURATION
# ------------------------
fasta_file = "P04637.fasta"  # Can contain multiple sequences
email = "johangeosy23768@gmail.com"
program = "blastp"
database = "uniprotkb_swissprot"
stype = "protein"
output_dir = "blast_results"  # Directory to save each result

# Create output folder if it doesn't exist
os.makedirs(output_dir, exist_ok=True)

# ------------------------
# READ MULTI-FASTA
# ------------------------
def read_fasta(file):
    sequences = {}
    header = None
    seq_lines = []

    with open(file) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if header:
                    sequences[header] = "".join(seq_lines)
                header = line[1:].split()[0]  # Use first word as ID
                seq_lines = []
            else:
                seq_lines.append(line)
        if header:
            sequences[header] = "".join(seq_lines)
    return sequences

sequences = read_fasta(fasta_file)
print(f"Found {len(sequences)} sequence(s) in {fasta_file}")

# ------------------------
# LOOP OVER SEQUENCES
# ------------------------
for seq_id, sequence in sequences.items():
    print("\n" + "-"*50)
    print(f"Submitting sequence: {seq_id}")
    print(sequence[:60] + "..." if len(sequence) > 60 else sequence)

    # 1. Submit job
    submit_url = "https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/run/"
    data = {
        "email": email,
        "program": program,
        "database": database,
        "sequence": sequence,
        "stype": stype
    }

    response = requests.post(submit_url, data=data)
    if response.status_code != 200:
        raise Exception(f"Failed to submit job for {seq_id}: {response.status_code} - {response.text}")

    job_id = response.text.strip()
    print(f"Job submitted! Job ID: {job_id}")

    # 2. Poll job status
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

    # 3. Retrieve results
    result_file = os.path.join(output_dir, f"{seq_id}_blast.txt")
    result_url = f"https://www.ebi.ac.uk/Tools/services/rest/ncbiblast/result/{job_id}/out"
    result_response = requests.get(result_url)

    if result_response.status_code == 200:
        with open(result_file, "w") as f:
            f.write(result_response.text)
        print(f"BLAST results saved to {result_file}")
    else:
        raise Exception(f"Failed to retrieve results for {seq_id}: {result_response.status_code} - {result_response.text}")
