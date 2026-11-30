# Campus Lost and Found Management System

**Python Mini Project**  
| Name | Roll Number | Role |
|---|---|---|
| Rupesh Prajapati | S26CSEU1707 | Team Leader; coordination, integration and overall workflow |
| Gaurish Vij | S26CSEU1638 | Python implementation, menu functions and CSV storage |
| Yati Chauhan | S26CSEU1831 | Problem research, requirements, workflow and test planning |
| Abhinav Kuma | S26CSEU1941 | Documentation, presentation and repository materials |

## Overview
A menu-driven Python console application for recording and searching lost and found belongings within a college campus. Reports are saved locally in a CSV file so they remain available after the program is restarted.

## Features
- Add a lost-item report
- Add a found-item report
- View all saved reports
- Search by item name, campus location, description or report type
- Validate required input fields
- Automatically create and append to the CSV data file
- Generate a report ID for each new entry

## Technology
- Python 3
- Built-in `csv`, `os`, and `datetime` modules
- CSV file storage
- Console-based user interface
- No external packages required

## Run the project
1. Install Python 3.
2. Download or clone this repository.
3. Open a terminal in the project folder.
4. Run:

```bash
python main.py
```

The file `lost_found_records.csv` is created automatically when the first report is saved.

## Data fields
`report_id`, `report_type`, `item_name`, `location`, `date`, `description`, `contact_method`

## Suggested test cases
| Test | Action | Expected result |
|---|---|---|
| 1 | Add a lost item | Report is saved with an ID |
| 2 | Add a found item | Report is saved with an ID |
| 3 | View all reports | All saved reports are displayed |
| 4 | Search an existing item/location | Matching reports are displayed |
| 5 | Search a non-existing keyword | Zero matches and no crash |
| 6 | Leave a required field blank | Application asks for a value again |
| 7 | Restart and view records | Previously saved records remain available |

## Limitations and future scope
This first version is a local console application. Records are stored only on the computer containing the CSV file. It does not automatically verify ownership or send notifications. Future versions may add a web interface, campus login, photo uploads, email notifications, administrator approval and a shared database.

## Privacy and safety
Contact details should be shared only with authorized campus users. Before returning an item, the claimant should verify ownership.

## Team details
Update the team-member and contribution details in the report and presentation before submission. Only include actual contributors.
