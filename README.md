# 

# \# Student Performance Analytics System

# 

# An interactive academic data analytics application built using Python, Pandas, NumPy, Matplotlib, Seaborn and Streamlit.

# 

# \## Project Overview

# 

# Student Performance Analytics is a data-driven application designed to analyse academic performance, identify performance patterns and generate meaningful insights through interactive visualizations.

# 

# The application supports both a built-in synthetic dataset and external CSV uploads.

# 

# \## Key Features

# 

# \- Synthetic student dataset generation

# \- Automated dataset inspection

# \- Data quality validation

# \- Missing value and duplicate detection

# \- Statistical analysis and aggregation

# \- Student performance classification

# \- Student ranking

# \- Subject-wise performance comparison

# \- Attendance and academic score analysis

# \- Interactive data visualizations

# \- CSV dataset upload

# \- Downloadable analytical reports

# \- Automated testing using Pytest

# 

# \## Technology Stack

# 

# | Technology | Purpose |

# |---|---|

# | Python | Core programming |

# | Pandas | Data processing |

# | NumPy | Numerical operations |

# | Matplotlib | Data visualization |

# | Seaborn | Statistical visualization |

# | Streamlit | Interactive dashboard |

# | Pytest | Automated testing |

# | Git \& GitHub | Version control |

# 

# \## Project Structure

# 

# ```text

# student-performance-analytics/

# │

# ├── data/

# │   ├── raw/

# │   │   └── student\_performance.csv

# │   └── processed/

# │

# ├── src/

# │   ├── generate\_data.py

# │   ├── inspect\_data.py

# │   ├── data\_cleaning.py

# │   ├── data\_validator.py

# │   ├── analysis.py

# │   ├── performance\_insights.py

# │   └── visualization.py

# │

# ├── tests/

# │   └── test\_data\_validator.py

# │

# ├── outputs/

# │   ├── charts/

# │   └── reports/

# │

# ├── docs/

# │

# ├── app.py

# ├── README.md

# ├── requirements.txt

# ├── requirements-dev.txt

# └── .gitignore

# ```

# 

# \## Installation

# 

# \### 1. Clone the repository

# 

# ```bash

# git clone https://github.com/VishnuLohitha-hub/student-performance-analytics.git

# ```

# 

# \### 2. Enter the project directory

# 

# ```bash

# cd student-performance-analytics

# ```

# 

# \### 3. Create a virtual environment

# 

# ```bash

# python -m venv .venv

# ```

# 

# \### 4. Activate the environment

# 

# Windows Git Bash:

# 

# ```bash

# source .venv/Scripts/activate

# ```

# 

# \### 5. Install dependencies

# 

# ```bash

# python -m pip install -r requirements-dev.txt

# ```

# 

# \## Run the Application

# 

# ```bash

# python -m streamlit run app.py

# ```

# 

# Open the local URL displayed in the terminal.

# 

# \## Run Automated Tests

# 

# ```bash

# python -m pytest tests/ -v

# ```

# 

# \## Dataset Information

# 

# The initial dataset is synthetically generated for demonstration and testing.

# 

# It contains fictional student records with:

# 

# \- Student ID

# \- Subject

# \- Attendance percentage

# \- Assignment scores

# \- Quiz scores

# \- Midterm scores

# \- Final examination scores

# 

# The application also supports compatible external CSV datasets.

# 

# \## Performance Categories

# 

# | Score | Category |

# |---|---|

# | 85–100 | Excellent |

# | 70–84.99 | Good |

# | 50–69.99 | Needs Improvement |

# | Below 50 | At Risk |

# 

# These are project-defined analytical categories and not official institutional grading standards.

# 

# \## Future Improvements

# 

# \- PDF report generation

# \- Advanced predictive analytics

# \- Additional interactive filters

# \- Database integration

# \- Role-based access

# \- Deployment and monitoring

# 

# \## Author

# 

# \*\*Vishnu Lohitha\*\*

# 

# GitHub: https://github.com/VishnuLohitha-hub

# 

# \## License

# 

# This project is currently shared without an open-source license. All rights are reserved by the author unless a license is added.



