# Description & Scenario of the Dataset:

- The data comes from a continuous flow process from an automotive manufacturer.		
- Sample rate is 1 Hz, meaning each row is created every 1 second with all measurments captured from the sensors. Please note that the measurements are noisy.	
		
- In the first stage, Machines 1, 2, and 3 operate in parallel, and feed their outputs into a combiner that combines the flows from all the first 3 machines. Output from the combiner is measured in 15 locations. These measurements are the primary measurements to predict.
- Next, the output from stage 1 flows into a stage 2, where Machines 4 and 5 process in series. Measurements are made again in the same 15 locations. These are the secondary measurements to predict.		
		
- Each measurement also has a Setpoint (target) that is the ideal to achieve.		
- The goal is to predict the measurements (or the error versus setpoints) for as many of the 15 measurements as possible.			

- Prediction of measurements after the first stage are the primary interest. Prediction of measurements after the second stage are nice-to-have but the data is much more noisy.	

---
		
# Variable naming :

~.C.Setpoint: Setpoint for Controlled variable
~.C.Actual: Actual value of Controlled variable
~.U.Actual: Actual value of Uncontrolled variable
Others: Environmental or raw material variables, States / events, etc.

---
		
# Dataset Row/Column Structure :	

Start col - End col - Description
0	0	Time stamp
1	2	Factory ambient conditions
3	6	First stage, Machine 1, raw material properties (material going in to Machine 1)
7	14	First stage, Machine 1 process variables
15	18	First stage, Machine 2, raw material properties (material going in to Machine 2)
19	26	First stage, Machine 2 process variables
27	30	First stage, Machine 3, raw material properties (material going in to Machine 3)
31	38	First stage, Machine 3 process variables
39	41	Combiner stage process parameters. Here we combines the outputs from Machines 1, 2, and 3.
42	71	PRIMARY OUTPUT TO CONTROL: Measurements of 15 features (in mm), along with setpoint or target for each
72	78	Second stage, Machine 4 process variables
79	85	Second stage, Machine 5 process variables
86	115	SECONDARY OUTPUT TO CONTROL: Measurements of 15 features (in mm), along with setpoint or target for each
		
		
		
		
