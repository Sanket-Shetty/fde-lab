# What the Spark UI shows, as text (while spark_ui.py is running)
api=localhost:4040/api/v1/applications
app=$(curl -s $api | jq -r '.[0].id')
echo "stage tasks rows_in shuffle_in shuffle_out"
curl -s $api/$app/stages | jq -r '.[] | select(.status == "COMPLETE" and .stageId > 0)
  | "\(.stageId) \(.numTasks) \(.inputRecords) \(.shuffleReadRecords) \(.shuffleWriteRecords)"'
