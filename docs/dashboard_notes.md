# Dashboard Notes

## Dashboard Purpose and Audience

This dashboard is designed for residential real estate agents working in Ames, Iowa, who want additional information to support property pricing decisions. It provides historical housing trends, neighborhood comparisons, and a predictive model estimating home sale prices based on property characteristics. Agents can use these tools as a starting point when evaluating a potential listing price and discussing pricing with homeowners. The dashboard supports professional judgment but does not replace a formal appraisal or current comparative market analysis.

## Dashboard Pages

**Page 1: What Happened?**

Explores historical home sales in Ames, Iowa, including average sale prices over time, the relationship between property quality and sale prices, and neighborhood comparisons. Users can filter by sale year.

**Page 2: How Good Are Predictions?**

Evaluates the Gradient Boosting model by comparing predicted and actual prices, measuring performance against a baseline, identifying the largest prediction errors, and displaying AI-generated summaries.

**Page 3: What Should We Do?**

Translates model results into practical pricing considerations. It highlights important model features, explains limitations, and includes an interactive calculator that estimates sale prices from user-provided property characteristics. The calculator displays an illustrative range based on the test-set MAE of approximately $22,079.

## AI Feature and Verification

The dashboard uses OpenAI's `gpt-5-mini` model to generate 2–3 sentence summaries of individual test-set predictions using actual and predicted prices, prediction errors, and selected property characteristics.

**Prompt used:**

> You are helping a real estate professional understand a home price prediction made by a machine learning model.
>
> Explain the following prediction in 2-3 concise sentences.
>
> Property ID: {sale_id}  
> Overall quality rating: {overall_qual} out of 10  
> Above-ground living area: {living_area} square feet  
> Bedrooms: {bedrooms}  
> Full bathrooms: {bathrooms}  
> Garage capacity: {garage_cars} cars  
> Year built: {year_built}  
> Age at time of sale: {house_age} years
>
> Actual sale price: ${actual:,.2f}  
> Predicted sale price: ${predicted:,.2f}  
> Prediction error: ${abs(error):,.2f}
>
> Explain whether the model overestimated or underestimated the sale price and briefly describe the prediction error.
>
> Only use the facts provided. Do not invent property characteristics, causes, or explanations that are not supported by the data.

I reviewed three AI-generated summaries against the underlying PostgreSQL records:

- **Sale 17:** Correctly identified a $6,709.44 underestimation, approximately 4.5% below the actual sale price.
- **Sale 27:** Correctly identified a $10,527 underestimation and accurately described the property's characteristics.
- **Sale 34:** Correctly identified a $6,748.13 underestimation, approximately 4.08% below the actual sale price.

All three summaries accurately reflected the underlying data. They describe prediction results but do not establish why the model produced a particular prediction.

**Estimated API cost:** Approximately $0.03 for all 175 summaries, based on published GPT-5 mini token pricing and estimated prompt and response lengths. This is an estimate rather than an exact billed amount.

## Future Improvements

With more time, I would incorporate more recent housing data so the model could better reflect current market conditions. The current dataset represents Ames home sales from 2006–2010, so predictions should be treated as historical model estimates rather than current property appraisals.