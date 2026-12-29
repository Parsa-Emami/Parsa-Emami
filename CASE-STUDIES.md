# Three backend engineering decisions

[Parsa Emami](https://parsaaemm.dev/about/) · [Résumé](https://parsaaemm.dev/resume/) · [LinkedIn](https://www.linkedin.com/in/parsaaemm/)

## Attestara — What does a passing release policy establish?

A release reviewer sees a green status. The file the reviewer downloaded might have changed after the report was generated. A policy decision alone cannot answer that question.

I separated the policy result, file integrity and signer trust in a Go CLI and a browser viewer. In the [viewer](https://parsa-emami.github.io/Attestara/#passport), select **Load example**. The report says **pass**. Both byte integrity and signer trust say **Not checked**. The displayed assessment stays **Unverified**.

The distinction matters when reviewing a release without access to the original files. Follow the [local verification walkthrough](REPRODUCE.md) to run the CLI against synthetic files. The documented successful verification exits 0. Changing a referenced file makes the check exit 2. The viewer alone cannot repeat that check.

[Source](https://github.com/Parsa-Emami/Attestara) · [Release checks](https://github.com/Parsa-Emami/Attestara/actions/runs/50506162198) · [Independent evaluation](https://github.com/Parsa-Emami/Attestara/issues/20)

## Demian — Can a practice run demonstrate backend capacity?

A phone can complete a game even when the service that records competition results is unavailable. I separated the static practice path from the Laravel API so that each can be tested independently.

Open the [practice build](https://parsa-emami.github.io/Demian/), start Dino Run and retry after a loss. The [checked-in preview](https://github.com/Parsa-Emami/Demian/tree/main/playable) can also be served locally without a database. This tests a player journey. It does not exercise ranking, redemption or a live prize system.

<a href="https://parsa-emami.github.io/Demian/"><img src="assets/profile-v7/demian-practice.webp" alt="Demian's pixel-art café with characters and on-screen movement controls. Open the unranked practice demo." width="584"></a>

For the service, inspect the [isolated 100-client job](https://github.com/Parsa-Emami/Demian/actions/runs/51903371788). It passed for that CI environment. A production estimate would also need the deployed database, real traffic patterns and operational measurements.

[Source](https://github.com/Parsa-Emami/Demian) · [Practice deployment](https://github.com/Parsa-Emami/Demian/actions/runs/51903371659) · [Mobile playtest](https://github.com/Parsa-Emami/Demian/issues/240)

## Backend Failure Atlas — What survives the gap between commit and send?

An order commits and the process exits before sending the event. I reproduced that boundary with a disk-backed SQLite fixture and a synthetic receiver. The fix saves an outbox record in the same transaction as the order. A relay can then discover pending work after a restart.

| BFA-008 observation | Direct send | Transactional outbox |
| --- | ---: | ---: |
| Orders committed | 1 | 1 |
| Recovery passes | 2 | 2 |
| Events delivered | 0 | 1 |
| Pending events at the end | 0 | 0 |

The empty queue looks healthy in both runs. Counting what arrived at the receiver catches the missing event. The result covers this failure schedule. A crash after delivery but before acknowledgement still calls for deduplication.

[Compare the recorded results](https://parsa-emami.github.io/backend-failure-atlas/cases/bfa-008-transactional-outbox/index.html) or follow the [setup](https://github.com/Parsa-Emami/backend-failure-atlas#verify-the-first-failure) and run these commands separately. The broken case exits 10 by design. The fixed case exits 0.

```sh
uv run --locked bfa run BFA-008 broken
uv run --locked bfa run BFA-008 fixed
```

[Source](https://github.com/Parsa-Emami/backend-failure-atlas) · [Verification run](https://github.com/Parsa-Emami/backend-failure-atlas/actions/runs/50768315289) · [Independent first-run protocol for BFA-001](https://github.com/Parsa-Emami/backend-failure-atlas/issues/7)

## Contributions accepted upstream

I contributed these changes to nine public projects in December 2026. Each link opens the merged pull request.

| Project | What I changed |
| --- | --- |
| unslop | [Isolated temporary files for concurrent renders](https://github.com/heydamir/unslop/pull/92), [preserved URLs in snapshots](https://github.com/heydamir/unslop/pull/91) and [fixed parsing of quoted metadata](https://github.com/heydamir/unslop/pull/93). |
| GeoSynapse | Added [field photo review and pedestrian route analysis](https://github.com/Mahyar-Zakeri/geo-synapse/pull/1) and [kept photo controls visible on mobile](https://github.com/Mahyar-Zakeri/geo-synapse/pull/2). |
| Archify | [Preserved Windows command quoting in a regression test](https://github.com/tt-a1i/archify/pull/1852). |
| Composer | Updated CLI help to [locate the active global binary directory](https://github.com/composer/composer/pull/13381). |
| Symfony | Documented [Messenger worker time limits](https://github.com/symfony/symfony-docs/pull/23629) and [translation export formats](https://github.com/symfony/symfony-docs/pull/23634). |
| PHP-DI | Added examples of [nested configuration arrays](https://github.com/PHP-DI/PHP-DI/pull/927) and [constructor property promotion](https://github.com/PHP-DI/PHP-DI/pull/925). |
| API Platform | Explained [how to give nested DTOs internal IRIs](https://github.com/api-platform/docs/pull/2407). |
| php-amqplib | Documented the [SSL connection constructor change in 3.6.0](https://github.com/php-amqplib/php-amqplib/pull/1260), wrote [runnable RabbitMQ examples](https://github.com/php-amqplib/php-amqplib/pull/1266) and [fixed the headers exchange demo arguments](https://github.com/php-amqplib/php-amqplib/pull/1267). |
| Awesome Honeypots | [Listed MirageMesh as a web honeypot](https://github.com/paralax/awesome-honeypots/pull/177). |

[Back to profile](README.md)
