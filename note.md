docker run -d `
  --name localstack `
  -p 4566:4566 `
  -e SERVICES=s3,dynamodb,sqs,sns,lambda `
  localstack/localstack:latest


  docker run -d  `
  -p 4566:4566 `
  -e SERVICES=s3,dynamodb,sqs,sns,lambda `
  localstack/localstack:latest