from flask import Flask, request, jsonify
from jobspy import scrape_jobs
from flask_cors import CORS
import pandas as pd

app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def home():
    return "Job Hunter Server is Running!"

@app.route('/search', methods=['GET'])
def search_jobs():
    # Get parameters from the extension
    role = request.args.get('role', 'Developer')
    location = request.args.get('location', '')
    
    if not location:
        location = None

    print(f"Searching for: {role} in {location}")

    try:
        # Run JobSpy scraper
        jobs = scrape_jobs(
            site_name=["indeed", "linkedin", "glassdoor"],
            search_term=role,
            location=location,
            results_wanted=10,
            hours_old=72,
            country_indeed='USA'
        )

        if jobs.empty:
            return jsonify({"count": 0, "results": []})

        # Convert to dictionary
        jobs_list = jobs.to_dict(orient='records')
        
        # Format results for the extension
        formatted_results = []
        for job in jobs_list:
            formatted_results.append({
                "title": job.get('title'),
                "company": {"display_name": job.get('company')},
                "location": {"display_name": job.get('location')},
                "salary_min": job.get('min_amount'),
                "salary_max": job.get('max_amount'),
                "redirect_url": job.get('job_url')
            })

        return jsonify({
            "count": len(formatted_results),
            "results": formatted_results
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
