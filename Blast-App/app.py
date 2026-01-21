import time
import requests
import re

# ------------------------
# Configuration
# ------------------------
program = "blastp"
database = "swissprot"
email = "johangeosy23768@gmail.com"
api_key = "19cdfd0aff303d3bd819b825832a7140ef09"

# ------------------------
# Hardcoded FASTA sequence
# ------------------------
query_sequence = """>protein1
MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGPDEAPRMPEAAPPVAPAPA"""

print("Query sequence being sent:")
print(query_sequence)
print("-" * 40)

# ------------------------
# Submit BLAST job
# ------------------------
url = "https://blast.ncbi.nlm.nih.gov/blast/Blast.cgi"
data = {
    "CMD": "Put",
    "PROGRAM": program,
    "DATABASE": database,
    "QUERY": query_sequence,
    "EMAIL": email,
    "API_KEY": api_key
}

response = requests.post(url, data=data)

# Extract RID and RTOE
rid_match = re.search(r"RID = ([\w-]+)", response.text)
rtoe_match = re.search(r"RTOE = (\d+)", response.text)

rid = rid_match.group(1)
rtoe = int(rtoe_match.group(1))

print(f"RID: {rid}")
print(f"Estimated time to completion: {rtoe} seconds")
time.sleep(rtoe)

# ------------------------
# Poll until results are ready
# ------------------------
while True:
    time.sleep(5)
    params = {
        "CMD": "Get",
        "FORMAT_OBJECT": "SearchInfo",
        "RID": rid
    }
    poll = requests.get(url, params=params)
    status_text = poll.text

    if "Status=WAITING" in status_text:
        print("Search still running...")
        continue
    elif "Status=FAILED" in status_text:
        raise Exception(f"Search {rid} failed.")
    elif "Status=UNKNOWN" in status_text:
        raise Exception(f"Search {rid} expired.")
    elif "Status=READY" in status_text:
        if "ThereAreHits=yes" in status_text:
            print("Search complete! Retrieving results...")
            break
        else:
            raise Exception("No hits found.")
    else:
        raise Exception("Unexpected status response.")

# ------------------------
# Retrieve and save results
# ------------------------
params = {
    "CMD": "Get",
    "RID": rid,
    "FORMAT_TYPE": "Text"  # you can also use "XML"
}
result = requests.get(url, params=params)

with open("blast_result.txt", "w") as f:
    f.write(result.text)

print("BLAST complete! Results saved to blast_result.txt")
