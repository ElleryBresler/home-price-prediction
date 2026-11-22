# Dashboard Notes

## Dashboard Purpose and Audience

This dashboard is designed for residential real estate agents working in Ames, Iowa, who want additional information to support property pricing decisions. The dashboard provides historical housing market trends, neighborhood comparisons, and a predictive model that estimates home sale prices based on property characteristics. An agent could use these tools as a starting point when evaluating a potential listing price and discussing pricing considerations with a homeowner. The dashboard is intended to support professional judgment rather than replace a formal property appraisal or current comparative market analysis.

## Dashboard Pages

**Page 1: What Happened?**

This page explores historical home sales in Ames, Iowa. It answers questions about how average sale prices have changed over time, how property quality relates to sale prices, and how prices compare across neighborhoods. Users can filter the data by sale year.

**Page 2: How Good Are Predictions?**

This page evaluates how accurately the selected Gradient Boosting model predicts home sale prices. It compares predicted and actual prices, evaluates model performance against a baseline, identifies the largest prediction errors, and displays AI-generated summaries of individual predictions.

**Page 3: What Should We Do?**

This page translates model results into practical pricing considerations. It highlights important model features, explains limitations, and includes an interactive calculator that estimates a home's sale price based on user-provided property characteristics. The calculator also displays an illustrative range using the model's test-set MAE of approximately $22,079.

## AI Feature and Verification

The dashboard uses OpenAI's `gpt-5-mini` model to generate 2–3 sentence summaries of individual test-set predictions. The summaries use actual and predicted sale prices, prediction errors, and selected property characteristics.

**Prompt used:**

> You are helping a real estate professional understand a home price prediction made by a machine learning model.
>
> Explain the following prediction in 2–3 concise sentences.
>
> The prompt supplies the property ID, overall quality, living area, bedrooms, bathrooms, garage capacity, year built, age at sale, actual sale price, predicted sale price, and prediction error.
>
> Explain whether the model overestimated or underestimated the sale price and briefly describe the prediction error.
>
> Only use the facts provided. Do not invent property characteristics, causes, or explanations that are not supported by the data.

I reviewed three AI-generated summaries against the underlying PostgreSQL records:

- **Sale 17:** Correctly identified a $6,709.44 underestimation, approximately 4.5% below the actual sale price.
- **Sale 27:** Correctly identified a $10,527 underestimation and accurately described the property's quality, square footage, bedrooms, bathrooms, garage capacity, and age.
- **Sale 34:** Correctly identified a $6,748.13 underestimation, approximately 4.08% below the actual sale price.

All three summaries accurately reflected the underlying data. The summaries describe prediction results but do not establish why the model produced a particular prediction.

**Estimated API cost:** The estimated cost of generating all 175 AI summaries was approximately $0.03 using OpenAI's GPT-5 mini model. This estimate is based on the published input and output token pricing and the approximate length of the prompts and generated summaries.
## Future Improvements

With more time, I would incorporate more recent housing data so the model could better reflect current market conditions. The current dataset represents Ames home sales from 2006–2010, so the predictions should be treated as historical model estimates rather than current property appraisals.