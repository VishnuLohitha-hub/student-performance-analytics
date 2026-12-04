

\# System Architecture



\## Overview



The application follows a modular Python architecture.



\## Data Flow



```text

Synthetic Dataset / Uploaded CSV

&#x20;             |

&#x20;             v

&#x20;      Data Validation

&#x20;             |

&#x20;             v

&#x20;      Data Processing

&#x20;             |

&#x20;             v

&#x20;     Statistical Analysis

&#x20;             |

&#x20;             v

&#x20;     Performance Insights

&#x20;             |

&#x20;             v

&#x20;      Data Visualization

&#x20;             |

&#x20;             v

&#x20;     Streamlit Dashboard

&#x20;             |

&#x20;             v

&#x20;     Downloadable Reports

```



\## Main Components



\### Data Generation

Creates fictional student academic records.



\### Data Validation

Checks required fields, numerical ranges, missing values and duplicate records.



\### Statistical Analysis

Calculates student and subject performance statistics.



\### Performance Insights

Categorizes students and identifies academic patterns.



\### Visualization

Generates statistical charts and heatmaps.



\### Dashboard

Provides interactive filtering, CSV upload and downloadable reports.



\## Testing



Pytest is used to test data validation and performance classification.



